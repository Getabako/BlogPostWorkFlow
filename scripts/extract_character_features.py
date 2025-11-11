#!/usr/bin/env python3
"""
キャラクター特徴抽出スクリプト
characterフォルダの画像からキャラクター特徴を抽出します
"""

import os
import json
import base64
from pathlib import Path
import requests


def encode_image_to_base64(image_path):
    """画像をBase64エンコード"""
    with open(image_path, 'rb') as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')


def analyze_character_with_gemini(image_path, api_key):
    """Gemini APIを使用してキャラクター画像を分析"""

    # 画像をBase64エンコード
    image_base64 = encode_image_to_base64(image_path)

    # 画像の拡張子からMIMEタイプを決定
    ext = Path(image_path).suffix.lower()
    mime_type = 'image/jpeg' if ext in ['.jpg', '.jpeg'] else 'image/png'

    # Gemini APIリクエストを作成
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent?key={api_key}"

    prompt = """この画像のキャラクターについて、以下の項目を日本語で分析してください：

1. 外見の特徴（全体的な印象）
2. 髪型と髪色
3. 目の特徴
4. 顔の特徴
5. 体型・身長
6. 服装やアクセサリー
7. 性格や雰囲気（見た目から推測）
8. その他の特徴

各項目について、できるだけ詳しく、画像生成AIが再現できるように具体的に説明してください。"""

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                    {
                        "inline_data": {
                            "mime_type": mime_type,
                            "data": image_base64
                        }
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.4,
            "topK": 32,
            "topP": 1,
            "maxOutputTokens": 2048,
        }
    }

    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()

        # レスポンスからテキストを抽出
        if 'candidates' in result and len(result['candidates']) > 0:
            candidate = result['candidates'][0]
            if 'content' in candidate and 'parts' in candidate['content']:
                text = candidate['content']['parts'][0].get('text', '')
                return text
        return None

    except Exception as e:
        print(f"    ✗ API エラー: {e}")
        return None


def extract_characters_from_folder(character_folder, api_key):
    """characterフォルダからキャラクター情報を抽出"""

    character_folder = Path(character_folder)

    if not character_folder.exists():
        print(f"警告: {character_folder} フォルダが見つかりません")
        print("ヒント: characterフォルダを作成して、キャラクター名/画像.png の形式で画像を配置してください")
        return []

    characters = []

    # キャラクターフォルダを探索
    for char_dir in character_folder.iterdir():
        if not char_dir.is_dir():
            continue

        character_name = char_dir.name
        print(f"\n{character_name} を分析中...")

        # 画像ファイルを探す
        image_files = list(char_dir.glob('*.png')) + list(char_dir.glob('*.jpg')) + list(char_dir.glob('*.jpeg'))

        if not image_files:
            print(f"  ⚠ {character_name} の画像が見つかりません")
            continue

        image_path = image_files[0]
        print(f"  画像: {image_path.name}")

        # Gemini APIで分析
        if api_key:
            features = analyze_character_with_gemini(image_path, api_key)

            if features:
                characters.append({
                    "name": character_name,
                    "image_path": str(image_path),
                    "features": features
                })
                print(f"  ✓ 分析完了")
            else:
                print(f"  ✗ 分析失敗")
        else:
            # APIキーがない場合はプレースホルダー
            characters.append({
                "name": character_name,
                "image_path": str(image_path),
                "features": f"{character_name}の特徴（APIキーが設定されていないため未分析）"
            })
            print(f"  ⚠ APIキーがないため、分析をスキップしました")

    return characters


def main():
    """メイン処理"""

    # API キーを取得
    api_key = os.getenv("GEMINI_API_KEY", "")

    if not api_key:
        print("⚠ 警告: GEMINI_API_KEYが設定されていません")
        print("⚠ キャラクター特徴の分析をスキップします\n")

    # characterフォルダからキャラクター情報を抽出
    characters = extract_characters_from_folder("character", api_key)

    if not characters:
        print("\nキャラクター情報が見つかりませんでした")
        print("characterフォルダに以下の構造で画像を配置してください：")
        print("  character/")
        print("    ├── キャラクター1/")
        print("    │   └── キャラクター1.png")
        print("    └── キャラクター2/")
        print("        └── キャラクター2.png")

        # 空のファイルを作成
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        with open(output_dir / "characters.json", "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)
        return

    # 出力ディレクトリを作成
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    # JSON形式で保存
    with open(output_dir / "characters.json", "w", encoding="utf-8") as f:
        json.dump(characters, f, ensure_ascii=False, indent=2)

    print("\n" + "="*50)
    print("✓ キャラクター特徴の抽出が完了しました")
    print(f"  - output/characters.json ({len(characters)}キャラクター)")
    print("="*50)


if __name__ == "__main__":
    main()
