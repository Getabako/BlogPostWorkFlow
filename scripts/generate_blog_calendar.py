#!/usr/bin/env python3
"""
ブログカレンダー生成スクリプト
index.html、既存投稿、キャラクター情報を元に複数日分のブログ記事計画を作成
"""

import os
import json
import requests
from pathlib import Path
from datetime import datetime, timedelta


def load_existing_posts(posts_folder="posts"):
    """既存のブログ投稿を読み込む"""
    posts_path = Path(posts_folder)
    existing_posts = []

    if posts_path.exists():
        for post_file in posts_path.glob("*.json"):
            try:
                with open(post_file, 'r', encoding='utf-8') as f:
                    post_data = json.load(f)
                    existing_posts.append(post_data)
            except Exception as e:
                print(f"  ⚠ {post_file.name} の読み込みに失敗: {e}")

    return existing_posts


def generate_calendar_with_gemini(
    business_summary,
    characters,
    existing_posts,
    user_prompt,
    num_days,
    api_key
):
    """Gemini APIを使用してブログカレンダーを生成"""

    # プロンプトを構築
    prompt = f"""あなたは優秀なブログコンテンツプランナーです。以下の情報を元に、{num_days}日分のブログ記事計画を作成してください。

## ビジネス情報
{business_summary}

## キャラクター情報
"""

    if characters:
        for char in characters:
            prompt += f"\n### {char['name']}\n{char['features'][:300]}...\n"
    else:
        prompt += "（キャラクター情報なし）\n"

    prompt += "\n## 既存の投稿"
    if existing_posts:
        prompt += f"\n既に{len(existing_posts)}件の記事があります。重複を避けてください。\n"
        for post in existing_posts[:5]:  # 最新5件を表示
            prompt += f"- {post.get('title', '無題')}\n"
    else:
        prompt += "\n（既存の投稿はありません）\n"

    if user_prompt:
        prompt += f"\n## ユーザーの要望\n{user_prompt}\n"

    prompt += f"""
## タスク
{num_days}日分のブログ記事計画を作成してください。各記事には以下を含めてください：

1. **タイトル**: 魅力的で検索に強いタイトル
2. **日付**: 今日から{num_days}日分
3. **概要**: 記事の簡単な説明（100文字程度）
4. **セクション**: 記事の構成（3〜5セクション）
   - 各セクションには見出しと内容の概要を記載
   - **重要: すべてのセクションに画像が必要です**
   - **重要: すべてのセクションに詳細な画像生成プロンプトを含めてください**

## 出力形式
必ずJSON配列形式で出力してください：

```json
[
  {{
    "day": 1,
    "date": "2025-01-15",
    "title": "記事タイトル",
    "summary": "記事の概要",
    "sections": [
      {{
        "heading": "セクション見出し",
        "content": "セクションの内容概要",
        "image_needed": true,
        "image_prompt": "詳細な画像生成プロンプト（キャラクター名、シーン、雰囲気を含む）"
      }},
      {{
        "heading": "セクション見出し2",
        "content": "セクションの内容概要2",
        "image_needed": true,
        "image_prompt": "詳細な画像生成プロンプト（キャラクター名、シーン、雰囲気を含む）"
      }}
    ]
  }}
]
```

## 重要な制約
- ビジネスの内容に関連した記事を作成すること
- キャラクターがいる場合は、記事にキャラクターを登場させること
- **必須**: すべてのセクションで "image_needed": true を設定すること
- **必須**: すべてのセクションに詳細な "image_prompt" を含めること
- 画像プロンプトには、キャラクター名、具体的なシーン描写、雰囲気を含めること
- 既存の投稿と重複しないテーマを選ぶこと
- JSONのみを出力し、説明文は不要です
- JSON以外のテキストは絶対に出力しないでください
"""

    # Gemini APIリクエスト
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent?key={api_key}"

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 1.0,
            "topK": 40,
            "topP": 0.95,
            "maxOutputTokens": 8192,
        }
    }

    try:
        print("  Gemini APIでカレンダーを生成中...")
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        result = response.json()

        # レスポンスからテキストを抽出
        if 'candidates' in result and len(result['candidates']) > 0:
            candidate = result['candidates'][0]
            if 'content' in candidate and 'parts' in candidate['content']:
                text = candidate['content']['parts'][0].get('text', '')

                # JSONを抽出（コードブロックから）
                import re
                json_match = re.search(r'```json\s*([\s\S]*?)\s*```', text)
                if json_match:
                    json_str = json_match.group(1)
                else:
                    # コードブロックがない場合は、全体をJSONとして解析
                    json_str = text

                # JSONをパース
                calendar_data = json.loads(json_str)

                # バリデーション: すべてのセクションに画像情報があるか確認
                valid = True
                for day_data in calendar_data:
                    for section in day_data.get('sections', []):
                        if not section.get('image_needed'):
                            print(f"    ⚠ Day {day_data.get('day')}: セクション「{section.get('heading')}」に image_needed がありません")
                            section['image_needed'] = True  # 自動で追加
                            valid = False
                        if not section.get('image_prompt'):
                            print(f"    ⚠ Day {day_data.get('day')}: セクション「{section.get('heading')}」に image_prompt がありません")
                            # デフォルトのプロンプトを生成
                            section['image_prompt'] = f"{section.get('heading', '')}のイラスト。明るく、プロフェッショナルな雰囲気で。"
                            valid = False

                if not valid:
                    print("    ⚠ 一部のセクションに画像情報が不足していたため、自動で補完しました")

                return calendar_data

        return None

    except Exception as e:
        print(f"  ✗ API エラー: {e}")
        return None


def main():
    """メイン処理"""

    # 環境変数から取得
    api_key = os.getenv("GEMINI_API_KEY", "")
    user_prompt = os.getenv("BLOG_PROMPT", "")
    num_days = int(os.getenv("NUM_DAYS", "7"))

    if not api_key:
        print("エラー: GEMINI_API_KEYが設定されていません")
        exit(1)

    print(f"ブログカレンダーを生成中... ({num_days}日分)")
    if user_prompt:
        print(f"ユーザープロンプト: {user_prompt}")

    # ビジネス情報を読み込み
    business_summary = ""
    if os.path.exists("output/business_summary.txt"):
        with open("output/business_summary.txt", 'r', encoding='utf-8') as f:
            business_summary = f.read()
        print(f"  ✓ ビジネス情報を読み込みました")
    else:
        print(f"  ⚠ business_summary.txt が見つかりません（スキップ）")

    # キャラクター情報を読み込み
    characters = []
    if os.path.exists("output/characters.json"):
        with open("output/characters.json", 'r', encoding='utf-8') as f:
            characters = json.load(f)
        print(f"  ✓ キャラクター情報を読み込みました ({len(characters)}キャラクター)")
    else:
        print(f"  ⚠ characters.json が見つかりません（スキップ）")

    # 既存の投稿を読み込み
    existing_posts = load_existing_posts()
    print(f"  ✓ 既存の投稿を読み込みました ({len(existing_posts)}件)")

    # Gemini APIでカレンダーを生成
    calendar_data = generate_calendar_with_gemini(
        business_summary,
        characters,
        existing_posts,
        user_prompt,
        num_days,
        api_key
    )

    if not calendar_data:
        print("エラー: カレンダーの生成に失敗しました")
        exit(1)

    # 出力ディレクトリを作成
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    # カレンダーをJSON形式で保存
    with open(output_dir / "blog_calendar.json", "w", encoding="utf-8") as f:
        json.dump(calendar_data, f, ensure_ascii=False, indent=2)

    print("\n" + "="*50)
    print("✓ ブログカレンダーの生成が完了しました")
    print(f"  - output/blog_calendar.json ({len(calendar_data)}記事)")
    print("="*50)

    # カレンダーの内容を表示
    for day_data in calendar_data[:3]:  # 最初の3日分を表示
        print(f"\n📅 Day {day_data['day']}: {day_data['title']}")
        print(f"   {day_data['summary']}")

        # セクションごとの画像情報を表示
        image_count = 0
        for section in day_data.get('sections', []):
            if section.get('image_needed', False):
                image_count += 1
                print(f"   🖼️  {section['heading']}: {section.get('image_prompt', '(なし)')[:60]}...")

        print(f"   画像数: {image_count}枚")


if __name__ == "__main__":
    main()
