#!/usr/bin/env python3
"""
ブログHTML生成スクリプト
カレンダーと画像を統合してリッチなHTMLを生成します
"""

import os
import json
from pathlib import Path
from datetime import datetime


def get_inline_css():
    """HTMLに統合するCSSスタイル"""
    return """
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }

    body {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif;
        line-height: 1.8;
        color: #2c3e50;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem 1rem;
        min-height: 100vh;
    }

    .container {
        max-width: 900px;
        margin: 0 auto;
        background: white;
        border-radius: 16px;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
        overflow: hidden;
    }

    .header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 3rem 2rem;
        text-align: center;
    }

    .header h1 {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
    }

    .header .date {
        font-size: 0.95rem;
        opacity: 0.9;
        font-weight: 300;
    }

    .content {
        padding: 3rem 2.5rem;
    }

    .section {
        margin-bottom: 3rem;
    }

    .section h2 {
        font-size: 1.8rem;
        color: #667eea;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 3px solid #667eea;
        font-weight: 600;
    }

    .section p {
        margin: 1.2rem 0;
        font-size: 1.05rem;
        text-align: justify;
        color: #34495e;
        line-height: 1.8;
    }

    .section img {
        width: 100%;
        max-width: 100%;
        height: auto;
        border-radius: 12px;
        margin: 2rem 0;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .section img:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2);
    }

    .summary {
        background: #f8f9fa;
        padding: 1.5rem;
        border-left: 4px solid #667eea;
        border-radius: 8px;
        margin: 2rem 0;
        font-size: 1.1rem;
        color: #555;
    }

    .footer {
        background: #f8f9fa;
        padding: 2rem;
        text-align: center;
        color: #6c757d;
        font-size: 0.9rem;
        border-top: 1px solid #e9ecef;
    }

    .footer .generated-by {
        margin-top: 1rem;
        font-style: italic;
        color: #667eea;
    }

    @media (max-width: 768px) {
        body {
            padding: 1rem 0.5rem;
        }

        .header {
            padding: 2rem 1.5rem;
        }

        .header h1 {
            font-size: 1.8rem;
        }

        .content {
            padding: 2rem 1.5rem;
        }

        .section h2 {
            font-size: 1.5rem;
        }

        .section p {
            font-size: 1rem;
        }
    }

    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .section {
        animation: fadeIn 0.6s ease-out;
    }
    """


def create_html_for_day(day_data, generated_images):
    """1日分のブログHTMLを生成"""

    title = day_data['title']
    date = day_data.get('date', datetime.now().strftime("%Y-%m-%d"))
    summary = day_data.get('summary', '')
    sections = day_data.get('sections', [])

    # 画像インデックスを作成
    day_num = day_data['day']
    image_map = {}
    for img in generated_images:
        if img['day'] == day_num:
            image_map[img['section']] = img['filename']

    # HTMLコンテンツを構築
    content_html = f'<div class="summary">{summary}</div>\n'

    for section in sections:
        heading = section.get('heading', '無題セクション')
        content = section.get('content', '')

        content_html += f'<div class="section">\n'
        content_html += f'  <h2>{heading}</h2>\n'

        # 画像があれば追加
        if section.get('image_needed') and heading in image_map:
            filename = image_map[heading]
            content_html += f'  <img src="images/{filename}" alt="{heading}の画像">\n'

        content_html += f'  <p>{content}</p>\n'
        content_html += f'</div>\n\n'

    # 完全なHTMLドキュメントを作成
    html = f"""<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{summary}">
    <title>{title}</title>
    <style>
{get_inline_css()}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{title}</h1>
            <div class="date">公開日: {date}</div>
        </div>

        <div class="content">
{content_html}
        </div>

        <div class="footer">
            <p>この記事をお読みいただきありがとうございました。</p>
            <p class="generated-by">🤖 自動生成ワークフローで作成されました</p>
        </div>
    </div>
</body>
</html>
"""
    return html


def main():
    """メイン処理"""

    # カレンダーを読み込み
    if not os.path.exists("output/blog_calendar.json"):
        print("エラー: blog_calendar.json が見つかりません")
        exit(1)

    with open("output/blog_calendar.json", 'r', encoding='utf-8') as f:
        calendar_data = json.load(f)

    # 生成された画像情報を読み込み
    generated_images = []
    if os.path.exists("output/generated_images.json"):
        with open("output/generated_images.json", 'r', encoding='utf-8') as f:
            generated_images = json.load(f)

    print(f"ブログHTMLを生成中... ({len(calendar_data)}日分)")

    # 出力ディレクトリを作成
    posts_dir = Path("posts")
    posts_dir.mkdir(exist_ok=True)

    # 各日のHTMLを生成
    for day_data in calendar_data:
        day_num = day_data['day']
        title = day_data['title']

        print(f"  Day {day_num}: {title}")

        # HTMLを生成
        html_content = create_html_for_day(day_data, generated_images)

        # ファイルとして保存
        filename = f"day{day_num:02d}.html"
        output_path = posts_dir / filename

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        # JSON形式でも保存（後で参照できるように）
        json_filename = f"day{day_num:02d}.json"
        json_path = posts_dir / json_filename

        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(day_data, f, ensure_ascii=False, indent=2)

    print("\n" + "="*50)
    print("✓ ブログHTMLの生成が完了しました")
    print(f"  - posts/ ({len(calendar_data)}件)")
    print("="*50)


if __name__ == "__main__":
    main()
