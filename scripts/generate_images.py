#!/usr/bin/env python3
"""
画像生成スクリプト
Gemini API (Imagen 3) を使用して画像を生成します
"""

import os
import json
import time
import base64
from pathlib import Path

try:
    from google import genai
    from google.genai import types
    from PIL import Image
    from io import BytesIO
    GENAI_AVAILABLE = True
except ImportError as e:
    GENAI_AVAILABLE = False
    print(f"警告: 必要なパッケージがインストールされていません: {e}")


def generate_image_with_imagen(prompt: str, api_key: str) -> bytes:
    """
    Imagen 3 APIを使って画像を生成
    """
    if not GENAI_AVAILABLE:
        raise ImportError("google-genai パッケージが必要です")

    try:
        # Gemini クライアントを作成
        client = genai.Client(api_key=api_key)

        # Imagen 3で画像を生成
        response = client.models.generate_images(
            model='imagen-3.0-generate-002',
            prompt=prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                aspect_ratio='16:9',  # ブログ記事用に横長
                safety_filter_level='block_some',
            )
        )

        # 生成された画像データを取得
        if response.generated_images and len(response.generated_images) > 0:
            generated_image = response.generated_images[0]
            image_bytes = generated_image.image.image_bytes
            return image_bytes
        else:
            raise Exception("画像が生成されませんでした")

    except Exception as e:
        print(f"    ✗ Imagen APIエラー: {e}")
        raise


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

    if not api_key:
        print("⚠ 警告: GEMINI_API_KEYが設定されていません")
        print("⚠ プレースホルダー画像を生成します")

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

    # 生成成功数とエラー数をカウント
    success_count = 0
    error_count = 0

    # 各画像を生成
    for idx, img_prompt in enumerate(image_prompts, 1):
        print(f"  [{idx}/{len(image_prompts)}] {img_prompt['section_heading']} の画像を生成中...")

        try:
            if api_key and GENAI_AVAILABLE:
                # Imagen 3 APIで画像生成
                image_data = generate_image_with_imagen(img_prompt['prompt'], api_key)
                success_count += 1
            else:
                # APIキーがない場合はプレースホルダー
                print("    ⚠ APIが利用できないため、プレースホルダー画像を使用します")
                image_data = create_placeholder_image(img_prompt['prompt'])
                error_count += 1

            # 画像ファイルとして保存
            output_path = output_dir / img_prompt['filename']
            with open(output_path, 'wb') as f:
                f.write(image_data)

            print(f"    ✓ 保存完了: {output_path}")

            # API レート制限対策
            if api_key and GENAI_AVAILABLE:
                time.sleep(1.5)

        except Exception as e:
            print(f"    ✗ エラー: {e}")
            error_count += 1
            # エラーの場合もプレースホルダーを作成
            try:
                image_data = create_placeholder_image(img_prompt['prompt'])
                output_path = output_dir / img_prompt['filename']
                with open(output_path, 'wb') as f:
                    f.write(image_data)
                print(f"    ⚠ プレースホルダー画像を保存しました")
            except Exception as fallback_error:
                print(f"    ✗ プレースホルダー画像の生成も失敗: {fallback_error}")

    print("\n" + "="*50)
    print("✓ 画像生成が完了しました")
    print(f"  - output/images/ ({len(image_prompts)}個のファイル)")
    print(f"  - 成功: {success_count}個")
    if error_count > 0:
        print(f"  - プレースホルダー/エラー: {error_count}個")
    print("="*50)


if __name__ == "__main__":
    main()
