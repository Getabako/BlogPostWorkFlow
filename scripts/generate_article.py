#!/usr/bin/env python3
"""
ブログ記事内容生成スクリプト
ユーザーのプロンプトから記事のMarkdownを生成します
"""

import os
import json
from datetime import datetime


def generate_article_structure(prompt: str, title: str = None) -> dict:
    """
    プロンプトから記事構造を生成
    実際の実装では、Claude APIやOpenAI APIを使用して生成できます
    """

    # タイトルが指定されていない場合は、プロンプトから生成
    if not title or title.strip() == "":
        title = f"{prompt[:50]}についての記事"

    # 記事構造を生成（セクション分け）
    article_structure = {
        "title": title,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "prompt": prompt,
        "sections": [
            {
                "heading": "はじめに",
                "content": f"この記事では、{prompt}について詳しく解説していきます。\n\n近年、この分野への関心が高まっており、多くの方が実践的な知識を求めています。",
                "image_needed": True,
                "image_section_id": "intro"
            },
            {
                "heading": "背景と重要性",
                "content": f"{prompt}は、現代社会において非常に重要なテーマです。\n\nこの分野を理解することで、より効果的な取り組みが可能になります。",
                "image_needed": True,
                "image_section_id": "background"
            },
            {
                "heading": "具体的な方法",
                "content": "ここでは、実際に取り組む際の具体的な手順を紹介します。\n\n1. まず初めに基礎を理解する\n2. 次に実践的なスキルを身につける\n3. 継続的に改善を行う\n\nこれらのステップを順番に進めることで、確実な成果を得ることができます。",
                "image_needed": True,
                "image_section_id": "methods"
            },
            {
                "heading": "注意点とベストプラクティス",
                "content": "実践する際には、いくつかの重要な注意点があります。\n\n- 焦らず段階的に進める\n- 定期的に振り返りを行う\n- 必要に応じて専門家のアドバイスを求める\n\nこれらのポイントを意識することで、より効果的な結果が期待できます。",
                "image_needed": True,
                "image_section_id": "tips"
            },
            {
                "heading": "まとめ",
                "content": f"この記事では、{prompt}について解説しました。\n\n重要なポイントを押さえて、ぜひ実践してみてください。継続的な取り組みが成功への鍵となります。",
                "image_needed": False,
                "image_section_id": None
            }
        ]
    }

    return article_structure


def create_markdown(article_structure: dict) -> str:
    """記事構造からMarkdownを生成"""

    md_content = f"# {article_structure['title']}\n\n"
    md_content += f"*公開日: {article_structure['date']}*\n\n"
    md_content += "---\n\n"

    for section in article_structure['sections']:
        md_content += f"## {section['heading']}\n\n"
        md_content += f"{section['content']}\n\n"

        if section['image_needed']:
            # 画像プレースホルダー
            md_content += f"![{section['heading']}の画像](images/{section['image_section_id']}.png)\n\n"

        md_content += "---\n\n"

    return md_content


def main():
    """メイン処理"""

    # 環境変数から取得
    blog_prompt = os.getenv("BLOG_PROMPT", "")
    article_title = os.getenv("ARTICLE_TITLE", "")

    if not blog_prompt:
        print("エラー: BLOG_PROMPTが設定されていません")
        exit(1)

    print(f"ブログ記事を生成中...")
    print(f"プロンプト: {blog_prompt}")

    # 記事構造を生成
    article_structure = generate_article_structure(blog_prompt, article_title)

    # Markdownを生成
    markdown_content = create_markdown(article_structure)

    # outputディレクトリに保存
    os.makedirs("output", exist_ok=True)

    # Markdownファイルとして保存
    with open("output/article.md", "w", encoding="utf-8") as f:
        f.write(markdown_content)

    # 記事構造もJSONとして保存（次のステップで使用）
    with open("output/article_structure.json", "w", encoding="utf-8") as f:
        json.dump(article_structure, f, ensure_ascii=False, indent=2)

    print("✓ 記事内容の生成が完了しました")
    print(f"  - output/article.md")
    print(f"  - output/article_structure.json")


if __name__ == "__main__":
    main()
