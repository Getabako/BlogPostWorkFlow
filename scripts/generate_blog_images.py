#!/usr/bin/env python3
"""
ブログ画像生成スクリプト
gemini-2.5-flash-imageを使用して、カレンダーから画像を生成します
WorkFlow_originの実装を正確に再現
"""

import os
import json
import base64
import time
import requests
from pathlib import Path


def encode_image_to_base64(image_path):
    """画像をBase64エンコード"""
    with open(image_path, 'rb') as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')


def find_character_image(character_name, characters_data):
    """キャラクター名から画像パスを検索"""
    for char in characters_data:
        if char['name'] in character_name or character_name in char['name']:
            return char.get('image_path')
    return None


def generate_image_with_gemini(
    prompt,
    character_image_path=None,
    api_key=None,
    aspect_ratio="16:9"
):
    """gemini-2.5-flash-imageで画像を生成（WorkFlow_origin実装）"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key={api_key}"

    # リクエストのパーツを構築
    parts = []

    # キャラクター画像がある場合は追加（Image-to-Image）
    temperature = 1.0
    if character_image_path and os.path.exists(character_image_path):
        image_base64 = encode_image_to_base64(character_image_path)
        ext = Path(character_image_path).suffix.lower()
        mime_type = 'image/jpeg' if ext in ['.jpg', '.jpeg'] else 'image/png'

        parts.append({
            "inlineData": {
                "mimeType": mime_type,
                "data": image_base64
            }
        })
        temperature = 0.4  # キャラクター画像を使う場合は忠実性を重視
        print(f"    → Image-to-Image モード（temperature={temperature}）")
    else:
        print(f"    → Text-to-Image モード（temperature={temperature}）")

    # プロンプトを追加
    parts.append({"text": prompt})

    # リクエストボディ
    payload = {
        "contents": [{
            "parts": parts
        }],
        "generationConfig": {
            "response_modalities": ["image"],
            "temperature": temperature,
            "aspect_ratio": aspect_ratio
        }
    }

    try:
        response = requests.post(
            url,
            headers={'Content-Type': 'application/json'},
            json=payload,
            timeout=60
        )

        if not response.ok:
            error_text = response.text
            print(f"    ✗ API Error {response.status_code}: {error_text[:200]}")
            return None

        result = response.json()

        # レスポンスから画像データを抽出（WorkFlow_origin形式）
        if 'candidates' in result and len(result['candidates']) > 0:
            candidate = result['candidates'][0]
            if 'content' in candidate and 'parts' in candidate['content']:
                for part in candidate['content']['parts']:
                    if 'inlineData' in part and 'data' in part['inlineData']:
                        image_base64 = part['inlineData']['data']
                        image_bytes = base64.b64decode(image_base64)
                        return image_bytes

        print(f"    ✗ 画像が生成されませんでした")
        print(f"    レスポンス: {json.dumps(result, ensure_ascii=False)[:300]}")
        return None

    except Exception as e:
        print(f"    ✗ Exception: {e}")
        return None


def generate_images_from_calendar(calendar_data, characters_data, api_key):
    """カレンダーから画像を生成"""

    output_dir = Path("output/images")
    output_dir.mkdir(parents=True, exist_ok=True)

    generated_images = []
    total_images = 0
    success_count = 0

    # カレンダーの各日を処理
    for day_data in calendar_data:
        day_num = day_data['day']
        print(f"\n📅 Day {day_num}: {day_data['title']}")

        image_index = 1

        # 各セクションを処理
        for section in day_data.get('sections', []):
            if not section.get('image_needed', False):
                continue

            total_images += 1
            image_prompt = section.get('image_prompt', '')

            if not image_prompt:
                print(f"  ⚠ セクション「{section['heading']}」に画像プロンプトがありません")
                continue

            print(f"  [{image_index}] {section['heading']}")
            print(f"      プロンプト: {image_prompt[:80]}...")

            # キャラクター画像を検索
            character_image_path = None
            for char in characters_data:
                if char['name'] in image_prompt:
                    character_image_path = char.get('image_path')
                    print(f"      キャラクター: {char['name']}")
                    break

            # 画像を生成
            image_bytes = generate_image_with_gemini(
                image_prompt,
                character_image_path,
                api_key,
                aspect_ratio="16:9"
            )

            if image_bytes:
                # 画像を保存
                filename = f"day{day_num:02d}_{image_index:02d}.png"
                output_path = output_dir / filename

                with open(output_path, 'wb') as f:
                    f.write(image_bytes)

                print(f"      ✓ 保存: {filename} ({len(image_bytes)} bytes)")

                generated_images.append({
                    "day": day_num,
                    "section": section['heading'],
                    "filename": filename,
                    "prompt": image_prompt
                })

                success_count += 1
            else:
                print(f"      ✗ 生成失敗")

            image_index += 1

            # レート制限対策
            time.sleep(2)

    return generated_images, success_count, total_images


def main():
    """メイン処理"""

    # API キーを取得
    api_key = os.getenv("GEMINI_API_KEY", "")

    if not api_key:
        print("エラー: GEMINI_API_KEYが設定されていません")
        exit(1)

    # カレンダーを読み込み
    if not os.path.exists("output/blog_calendar.json"):
        print("エラー: blog_calendar.json が見つかりません")
        print("先にブログカレンダーを生成してください")
        exit(1)

    with open("output/blog_calendar.json", 'r', encoding='utf-8') as f:
        calendar_data = json.load(f)

    print(f"ブログカレンダーを読み込みました ({len(calendar_data)}日分)")

    # キャラクター情報を読み込み
    characters_data = []
    if os.path.exists("output/characters.json"):
        with open("output/characters.json", 'r', encoding='utf-8') as f:
            characters_data = json.load(f)
        print(f"キャラクター情報を読み込みました ({len(characters_data)}キャラクター)")

    # 画像を生成
    print("\n" + "="*50)
    print("画像生成を開始します...")
    print("="*50)

    generated_images, success_count, total_images = generate_images_from_calendar(
        calendar_data,
        characters_data,
        api_key
    )

    # 生成した画像情報を保存
    output_dir = Path("output")
    with open(output_dir / "generated_images.json", "w", encoding="utf-8") as f:
        json.dump(generated_images, f, ensure_ascii=False, indent=2)

    print("\n" + "="*50)
    print("✓ 画像生成が完了しました")
    print(f"  - 成功: {success_count}/{total_images}枚")
    print(f"  - output/images/")
    print(f"  - output/generated_images.json")
    print("="*50)


if __name__ == "__main__":
    main()
