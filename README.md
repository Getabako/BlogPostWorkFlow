# ブログ記事自動生成ワークフロー

GitHub Actions を使用してブログ記事を自動生成するワークフローシステムです。
簡単なプロンプトを入力するだけで、画像付きのリッチなHTML記事を自動生成します。

## 特徴

- GitHub Actions上で完全に動作
- テキストエリアに簡単なプロンプトを入力するだけで記事生成
- Markdown形式で記事を作成
- 各セクションごとに画像プロンプトを自動生成
- Gemini APIを使用した画像生成
- リッチなデザインのHTML出力（CSS統合済み）
- モダンなレスポンシブデザイン

## セットアップ

### 1. リポジトリのセットアップ

このリポジトリをGitHubにプッシュします。

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin <your-repository-url>
git push -u origin main
```

### 2. Gemini API キーの設定

1. [Google AI Studio](https://makersuite.google.com/app/apikey) でGemini APIキーを取得
2. GitHubリポジトリの Settings > Secrets and variables > Actions に移動
3. 新しいシークレット `GEMINI_API_KEY` を作成し、APIキーを設定

## 使用方法

### ブログ記事の生成

1. GitHubリポジトリの **Actions** タブに移動
2. **ブログ記事自動生成** ワークフローを選択
3. **Run workflow** ボタンをクリック
4. 以下の情報を入力：
   - **blog_prompt**: 記事のテーマや内容（例: "AIを活用した生産性向上の方法"）
   - **article_title**: 記事のタイトル（オプション、空欄の場合は自動生成）
5. **Run workflow** を実行

### 生成されるファイル

ワークフロー実行後、以下のファイルが `Artifacts` としてダウンロード可能になります：

- `output/article.md` - Markdown形式の記事
- `output/article.html` - リッチなデザインのHTML記事
- `output/image_prompts.md` - 画像プロンプト一覧
- `output/images/*.png` - 生成された画像ファイル

## プロジェクト構造

```
BlogPostWorkFlow/
├── .github/
│   └── workflows/
│       └── generate-blog.yml          # GitHub Actionsワークフロー
├── scripts/
│   ├── generate_article.py            # 記事内容生成スクリプト
│   ├── generate_image_prompts.py      # 画像プロンプト生成スクリプト
│   ├── generate_images.py             # 画像生成スクリプト (Gemini API)
│   └── convert_to_html.py             # Markdown→HTML変換スクリプト
├── output/                            # 生成ファイルの出力先
├── requirements.txt                   # Pythonパッケージ依存関係
└── README.md                          # このファイル
```

## ワークフローの流れ

1. **記事内容生成**: プロンプトから記事の構造と内容を生成
2. **画像プロンプト生成**: 各セクションに適した画像プロンプトを作成
3. **画像生成**: Gemini APIを使用して画像を生成
4. **HTML変換**: MarkdownをリッチなデザインのHTMLに変換

## カスタマイズ

### 記事構造のカスタマイズ

`scripts/generate_article.py` の `generate_article_structure()` 関数を編集して、記事の構造をカスタマイズできます。

### デザインのカスタマイズ

`scripts/convert_to_html.py` の `get_inline_css()` 関数を編集して、HTMLのデザインをカスタマイズできます。

### AI APIの追加

記事生成に Claude API や OpenAI API を使用したい場合は、`scripts/generate_article.py` に API連携コードを追加してください。

## トラブルシューティング

### 画像が生成されない

- Gemini API キーが正しく設定されているか確認してください
- APIキーが設定されていない場合は、プレースホルダー画像が生成されます

### ワークフローが失敗する

- GitHub Actionsのログを確認してください
- Pythonパッケージの依存関係が正しくインストールされているか確認してください

## ライセンス

MIT License
