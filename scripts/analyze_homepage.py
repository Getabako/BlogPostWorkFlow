#!/usr/bin/env python3
"""
index.html解析スクリプト
ホームページから事業情報を抽出します
"""

import os
import json
import re
from pathlib import Path
from bs4 import BeautifulSoup
from collections import Counter


def extract_text_from_html(html_content):
    """HTMLからテキストを抽出"""
    soup = BeautifulSoup(html_content, 'html.parser')

    # スクリプトとスタイルを削除
    for script in soup(["script", "style"]):
        script.decompose()

    return soup.get_text()


def analyze_sections(soup):
    """セクション情報を抽出"""
    sections = []

    # section タグを検索
    for section in soup.find_all('section'):
        section_data = {}

        # セクションのIDやクラスを取得
        section_data['id'] = section.get('id', '')
        section_data['class'] = ' '.join(section.get('class', []))

        # 見出しを抽出
        headings = []
        for h in section.find_all(['h1', 'h2', 'h3', 'h4']):
            headings.append(h.get_text(strip=True))
        section_data['headings'] = headings

        # テキスト内容を抽出（簡略化）
        text_content = section.get_text(strip=True, separator=' ')
        section_data['content'] = text_content[:500] if text_content else ''

        sections.append(section_data)

    return sections


def extract_keywords(text, top_n=20):
    """テキストからキーワードを抽出"""
    # 日本語のストップワード（簡易版）
    stopwords = set([
        'の', 'に', 'は', 'を', 'た', 'が', 'で', 'て', 'と', 'し', 'れ', 'さ', 'ある', 'いる',
        'も', 'する', 'から', 'な', 'こと', 'として', 'い', 'や', 'れる', 'など', 'なっ',
        'ない', 'この', 'ため', 'その', 'あっ', 'よう', 'また', 'もの', 'という', 'あり',
        'まで', 'られ', 'なる', 'へ', 'か', 'だ', 'これ', 'によって', 'により', 'おり',
        'より', 'による', 'ず', 'なり', 'られる', 'において', 'ば', 'なかっ', 'なく', 'しかし',
        'について', 'せ', 'だっ', 'その後', 'できる', 'それ', 'う', 'ので', 'なお', 'のみ',
        'でき', 'き', 'つ', 'における', 'および', 'いう', 'さらに', 'でも', 'ら', 'たり',
        'その他', 'に関する', 'たち', 'ます', 'ん', 'なら', 'に対して', '特に', 'せる',
        '及び', 'これら', 'とき', 'では', 'にて', 'ば', 'なり', 'ください', 'です', 'ます'
    ])

    # 単語を抽出（簡易的に2文字以上の単語を抽出）
    words = re.findall(r'[ぁ-んァ-ンー一-龥々a-zA-Z]+', text)
    words = [w for w in words if len(w) >= 2 and w not in stopwords]

    # 頻出単語を集計
    word_counts = Counter(words)
    top_keywords = word_counts.most_common(top_n)

    return [word for word, count in top_keywords]


def analyze_homepage(html_path):
    """ホームページを解析してビジネス情報を抽出"""

    # HTMLファイルを読み込み
    with open(html_path, 'r', encoding='utf-8') as f:
        html_content = f.read()

    soup = BeautifulSoup(html_content, 'html.parser')

    # 基本情報を抽出
    business_info = {}

    # タイトル
    title = soup.find('title')
    business_info['title'] = title.get_text(strip=True) if title else ''

    # メタディスクリプション
    meta_desc = soup.find('meta', attrs={'name': 'description'})
    business_info['description'] = meta_desc.get('content', '') if meta_desc else ''

    # セクション情報
    business_info['sections'] = analyze_sections(soup)

    # テキスト全体を抽出
    full_text = extract_text_from_html(html_content)

    # キーワード抽出
    business_info['keywords'] = extract_keywords(full_text, top_n=20)

    # サマリーテキストを生成
    summary_lines = []
    summary_lines.append(f"# {business_info['title']}\n")
    summary_lines.append(f"## 概要")
    summary_lines.append(business_info['description'])
    summary_lines.append(f"\n## 主要なキーワード")
    summary_lines.append(', '.join(business_info['keywords']))
    summary_lines.append(f"\n## セクション情報")

    for idx, section in enumerate(business_info['sections'][:10], 1):
        if section['headings']:
            summary_lines.append(f"\n### セクション {idx}: {', '.join(section['headings'][:3])}")
            if section['content']:
                summary_lines.append(section['content'][:200] + '...')

    summary_text = '\n'.join(summary_lines)

    return business_info, summary_text


def main():
    """メイン処理"""

    # index.htmlのパスを確認
    index_path = "index.html"

    if not os.path.exists(index_path):
        print(f"エラー: {index_path} が見つかりません")
        print("ヒント: リポジトリのルートディレクトリに index.html を配置してください")
        exit(1)

    print("index.htmlを解析中...")

    # ホームページを解析
    business_info, summary_text = analyze_homepage(index_path)

    # 出力ディレクトリを作成
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    # JSON形式で保存
    with open(output_dir / "business_info.json", "w", encoding="utf-8") as f:
        json.dump(business_info, f, ensure_ascii=False, indent=2)

    # サマリーテキストを保存
    with open(output_dir / "business_summary.txt", "w", encoding="utf-8") as f:
        f.write(summary_text)

    print("✓ ホームページ解析が完了しました")
    print(f"  - output/business_info.json")
    print(f"  - output/business_summary.txt")
    print(f"\nビジネス情報:")
    print(f"  - タイトル: {business_info['title']}")
    print(f"  - キーワード数: {len(business_info['keywords'])}個")
    print(f"  - セクション数: {len(business_info['sections'])}個")


if __name__ == "__main__":
    main()
