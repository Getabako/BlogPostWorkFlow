#!/usr/bin/env python3
"""
画像生成スクリプト
Gemini APIを使用して画像を生成します
"""

import os
import json
import time
import base64
from pathlib import Path

try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False
    print("警告: google-generativeai がインストールされていません")


def generate_image_with_gemini(prompt: str, api_key: str) -> bytes:
    """
    Gemini APIを使って画像を生成
    注: 実際のGemini APIのイメージ生成機能を使用します
    """
    if not GENAI_AVAILABLE:
        raise ImportError("google-generativeai パッケージが必要です")

    # Gemini APIの設定
    genai.configure(api_key=api_key)

    # 画像生成用のモデルを使用
    # 注: Gemini APIのイメージ生成は imagen-3 などを使用
    # 2024年時点での実装例
    try:
        # Imagen 3を使用（Geminiの画像生成API）
        model = genai.ImageGenerationModel("imagen-3.0-generate-001")

        response = model.generate_images(
            prompt=prompt,
            number_of_images=1,
            aspect_ratio="16:9",  # ブログ記事用に横長
            safety_filter_level="block_some",
        )

        # 生成された画像データを取得
        if response.images:
            image_data = response.images[0]._image_bytes
            return image_data
        else:
            raise Exception("画像が生成されませんでした")

    except Exception as e:
        print(f"Gemini APIでの画像生成エラー: {e}")
        # フォールバック: プレースホルダー画像を生成
        return create_placeholder_image(prompt)


def create_placeholder_image(prompt: str) -> bytes:
    """
    プレースホルダー画像を生成（APIが利用できない場合）
    """
    try:
        from PIL import Image, ImageDraw, ImageFont
        import io

        # 1280x720のプレースホルダー画像を作成
        img = Image.new('RGB', (1280, 720), color=(240, 240, 245))
        draw = ImageDraw.Draw(img)

        # テキストを描画
        text_lines = [
            "画像プレースホルダー",
            "",
            f"プロンプト:",
            prompt[:50] + "..." if len(prompt) > 50 else prompt
        ]

        y_offset = 250
        for line in text_lines:
            # フォントサイズを調整
            bbox = draw.textbbox((0, 0), line)
            text_width = bbox[2] - bbox[0]
            x_position = (1280 - text_width) // 2
            draw.text((x_position, y_offset), line, fill=(100, 100, 120))
            y_offset += 40

        # バイトデータとして返す
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG')
        return img_byte_arr.getvalue()

    except ImportError:
        # PILも利用できない場合は、最小限のPNG画像を返す
        # 1x1の透明PNG
        return base64.b64decode(
            'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=='
        )


def main():
    """メイン処理"""

    # API キーを取得
    api_key = os.getenv("GEMINI_API_KEY", "")

    # 画像プロンプトJSONを読み込み
    try:
        with open("output/image_prompts.json", "r", encoding="utf-8") as f:
            image_prompts = json.load(f)
    except FileNotFoundError:
        print("エラー: output/image_prompts.json が見つかりません")
        exit(1)

    print(f"画像を生成中... ({len(image_prompts)}個)")

    # 出力ディレクトリを作成
    output_dir = Path("output/images")
    output_dir.mkdir(parents=True, exist_ok=True)

    # 各画像を生成
    for idx, img_prompt in enumerate(image_prompts, 1):
        print(f"  [{idx}/{len(image_prompts)}] {img_prompt['section_heading']} の画像を生成中...")

        try:
            if api_key and GENAI_AVAILABLE:
                # Gemini APIで画像生成
                image_data = generate_image_with_gemini(img_prompt['prompt'], api_key)
            else:
                # APIキーがない場合はプレースホルダー
                print("    ⚠ APIキーが設定されていないため、プレースホルダー画像を使用します")
                image_data = create_placeholder_image(img_prompt['prompt'])

            # 画像ファイルとして保存
            output_path = output_dir / img_prompt['filename']
            with open(output_path, 'wb') as f:
                f.write(image_data)

            print(f"    ✓ 保存完了: {output_path}")

            # API レート制限対策
            if api_key and GENAI_AVAILABLE:
                time.sleep(1)

        except Exception as e:
            print(f"    ✗ エラー: {e}")
            # エラーの場合もプレースホルダーを作成
            image_data = create_placeholder_image(img_prompt['prompt'])
            output_path = output_dir / img_prompt['filename']
            with open(output_path, 'wb') as f:
                f.write(image_data)

    print("✓ 画像生成が完了しました")
    print(f"  - output/images/ ({len(image_prompts)}個のファイル)")


if __name__ == "__main__":
    main()
