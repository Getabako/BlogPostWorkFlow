#!/usr/bin/env python3
"""
画像プロンプト生成スクリプト
記事の各セクションに適した画像生成用プロンプトを作成します
"""

import os
import json


def generate_image_prompt(section_heading: str, section_content: str, article_title: str) -> str:
    """
    セクションの内容から画像生成用プロンプトを作成
    """

    # 基本的な画像スタイル設定
    base_style = "高品質、プロフェッショナル、モダンなデザイン、明るい色調"

    # セクション見出しとコンテンツを組み合わせてプロンプトを生成
    prompt = f"""
{article_title}の記事用の画像を生成してください。

セクション: {section_heading}
コンテンツの概要: {section_content[:200]}...

スタイル: {base_style}
画像のイメージ: {section_heading}を視覚的に表現した、わかりやすいイラストまたは図解
""".strip()

    return prompt


def main():
    """メイン処理"""

    # 記事構造JSONを読み込み
    try:
        with open("output/article_structure.json", "r", encoding="utf-8") as f:
            article_structure = json.load(f)
    except FileNotFoundError:
        print("エラー: output/article_structure.json が見つかりません")
        exit(1)

    print("画像プロンプトを生成中...")

    # 画像プロンプト一覧
    image_prompts = []

    for section in article_structure['sections']:
        if section.get('image_needed', False):
            image_id = section['image_section_id']
            prompt = generate_image_prompt(
                section['heading'],
                section['content'],
                article_structure['title']
            )

            image_prompts.append({
                "image_id": image_id,
                "section_heading": section['heading'],
                "prompt": prompt,
                "filename": f"{image_id}.png"
            })

    # 画像プロンプトをMarkdownファイルとして保存
    md_content = f"# 画像生成プロンプト一覧\n\n"
    md_content += f"記事: {article_structure['title']}\n\n"
    md_content += "---\n\n"

    for idx, img_prompt in enumerate(image_prompts, 1):
        md_content += f"## 画像 {idx}: {img_prompt['section_heading']}\n\n"
        md_content += f"**ファイル名**: `{img_prompt['filename']}`\n\n"
        md_content += f"**プロンプト**:\n```\n{img_prompt['prompt']}\n```\n\n"
        md_content += "---\n\n"

    # Markdownとして保存
    with open("output/image_prompts.md", "w", encoding="utf-8") as f:
        f.write(md_content)

    # JSONとしても保存（次のステップで使用）
    with open("output/image_prompts.json", "w", encoding="utf-8") as f:
        json.dump(image_prompts, f, ensure_ascii=False, indent=2)

    print("✓ 画像プロンプトの生成が完了しました")
    print(f"  - output/image_prompts.md ({len(image_prompts)}個の画像プロンプト)")
    print(f"  - output/image_prompts.json")


if __name__ == "__main__":
    main()
