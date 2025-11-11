#!/usr/bin/env python3
"""
Markdown→HTML変換スクリプト
生成されたMarkdownをリッチなデザインのHTMLに変換します
"""

import os
import json
from pathlib import Path
import markdown
from datetime import datetime


def get_inline_css() -> str:
    """
    HTMLに統合するCSSスタイル
    モダンでリッチなデザイン
    """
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

    .content h2 {
        font-size: 1.8rem;
        color: #667eea;
        margin: 2.5rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 3px solid #667eea;
        font-weight: 600;
    }

    .content h2:first-of-type {
        margin-top: 0;
    }

    .content p {
        margin: 1.2rem 0;
        font-size: 1.05rem;
        text-align: justify;
        color: #34495e;
    }

    .content img {
        width: 100%;
        max-width: 100%;
        height: auto;
        border-radius: 12px;
        margin: 2rem 0;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .content img:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2);
    }

    .content ul, .content ol {
        margin: 1.5rem 0 1.5rem 2rem;
        font-size: 1.05rem;
    }

    .content li {
        margin: 0.8rem 0;
        color: #34495e;
    }

    .content li::marker {
        color: #667eea;
        font-weight: bold;
    }

    .content hr {
        border: none;
        height: 1px;
        background: linear-gradient(to right, transparent, #ddd, transparent);
        margin: 2.5rem 0;
    }

    .content code {
        background: #f8f9fa;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        font-family: 'Monaco', 'Courier New', monospace;
        font-size: 0.9rem;
        color: #e83e8c;
    }

    .content pre {
        background: #282c34;
        color: #abb2bf;
        padding: 1.5rem;
        border-radius: 8px;
        overflow-x: auto;
        margin: 1.5rem 0;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    }

    .content pre code {
        background: none;
        padding: 0;
        color: inherit;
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

        .content h2 {
            font-size: 1.5rem;
        }

        .content p, .content li {
            font-size: 1rem;
        }
    }

    /* アニメーション */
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

    .content > * {
        animation: fadeIn 0.6s ease-out;
    }
    """


def create_html_template(title: str, date: str, content_html: str) -> str:
    """
    HTMLテンプレートを作成
    """

    html = f"""<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{title}">
    <meta name="author" content="Blog Post Workflow">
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
            <p class="generated-by">自動生成ワークフローで作成されました</p>
        </div>
    </div>
</body>
</html>
"""
    return html


def main():
    """メイン処理"""

    # Markdownファイルを読み込み
    try:
        with open("output/article.md", "r", encoding="utf-8") as f:
            md_content = f.read()
    except FileNotFoundError:
        print("エラー: output/article.md が見つかりません")
        exit(1)

    # 記事構造JSONを読み込み（タイトルと日付を取得）
    try:
        with open("output/article_structure.json", "r", encoding="utf-8") as f:
            article_structure = json.load(f)
            title = article_structure['title']
            date = article_structure['date']
    except FileNotFoundError:
        title = "ブログ記事"
        date = datetime.now().strftime("%Y-%m-%d")

    print("Markdown→HTML変換中...")

    # Markdownを HTMLに変換
    md = markdown.Markdown(extensions=['extra', 'codehilite', 'toc'])
    content_html = md.convert(md_content)

    # HTMLテンプレートに統合
    html_output = create_html_template(title, date, content_html)

    # HTMLファイルとして保存
    output_path = "output/article.html"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_output)

    print("✓ HTML変換が完了しました")
    print(f"  - {output_path}")


if __name__ == "__main__":
    main()
