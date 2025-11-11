# ブログ記事自動生成ワークフロー

GitHub Actions とGemini APIを使用して、複数日分のブログ記事を自動生成するワークフローシステムです。
index.htmlの内容、既存投稿、キャラクター情報を分析して、コンテキストに沿ったブログ記事を画像付きで生成します。

## 特徴

- **index.html連携**: ホームページの内容を解析してブログに反映
- **キャラクター統合**: characterフォルダの画像から特徴を抽出し、記事に登場
- **複数日分生成**: 指定した日数分のブログ記事を一度に生成
- **既存投稿分析**: postsフォルダの記事を読み取り、重複を回避
- **gemini-2.5-flash-image**: 最新のGemini APIで高品質な画像を生成
- **Image-to-Image**: キャラクター画像を参照して一貫性のある画像生成
- **リッチなHTML**: CSS統合済みの美しいブログデザイン
- **GitHub Actions**: 完全自動化されたワークフロー

## セットアップ

### 1. リポジトリの準備

```bash
git clone <your-repository-url>
cd BlogPostWorkFlow
```

### 2. 必要なファイルの配置

#### index.html（推奨）
ルートディレクトリに `index.html` を配置します。これがブログのコンテキストとして使用されます。

#### characterフォルダ（オプション）
キャラクターを記事に登場させたい場合：

```
character/
├── キャラクター1/
│   └── キャラクター1.png
└── キャラクター2/
    └── キャラクター2.png
```

### 3. Gemini API キーの設定

1. [Google AI Studio](https://makersuite.google.com/app/apikey) でGemini APIキーを取得
2. GitHubリポジトリの **Settings** > **Secrets and variables** > **Actions**
3. **New repository secret** をクリック
4. Name: `GEMINI_API_KEY`、Secret: APIキーを入力

## 使用方法

### ブログ記事の生成

1. GitHubリポジトリの **Actions** タブに移動
2. **ブログ記事自動生成** ワークフローを選択
3. **Run workflow** をクリック
4. 以下を入力：
   - **blog_prompt**: テーマやプロンプト（例: "AIとプログラミング教育について"）
   - **num_days**: 生成する記事の日数（例: 7）
5. **Run workflow** を実行

### 生成されるファイル

ワークフロー実行後、Artifactsから以下をダウンロード：

```
blog-posts-<番号>/
├── output/
│   ├── business_info.json        # index.html解析結果
│   ├── business_summary.txt      # ビジネスサマリー
│   ├── characters.json           # キャラクター情報
│   ├── blog_calendar.json        # ブログカレンダー
│   ├── generated_images.json     # 生成画像情報
│   └── images/                   # 生成された画像
│       ├── day01_01.png
│       ├── day01_02.png
│       └── ...
└── posts/
    ├── day01.html                # Day 1のブログHTML
    ├── day01.json                # Day 1のメタデータ
    ├── day02.html
    └── ...
```

## プロジェクト構造

```
BlogPostWorkFlow/
├── .github/
│   └── workflows/
│       └── generate-blog.yml          # GitHub Actionsワークフロー
├── scripts/
│   ├── analyze_homepage.py            # index.html解析
│   ├── extract_character_features.py  # キャラクター特徴抽出
│   ├── generate_blog_calendar.py      # ブログカレンダー生成
│   ├── generate_blog_images.py        # 画像生成（gemini-2.5-flash-image）
│   └── create_blog_html.py            # HTML生成
├── character/                         # キャラクター画像フォルダ
├── posts/                             # 生成されたブログ記事
├── output/                            # 中間生成ファイル
├── index.html                         # ホームページ（解析対象）
├── requirements.txt                   # Python依存関係
└── README.md                          # このファイル
```

## ワークフローの流れ

```mermaid
graph TD
    A[index.html解析] --> B[キャラクター特徴抽出]
    B --> C[ブログカレンダー生成]
    C --> D[画像生成]
    D --> E[ブログHTML生成]
    E --> F[Artifactsに保存]
```

1. **index.html解析**: ホームページからビジネス情報とキーワードを抽出
2. **キャラクター特徴抽出**: characterフォルダの画像をGemini APIで分析
3. **ブログカレンダー生成**: Gemini APIで指定日数分の記事計画を作成
4. **画像生成**: gemini-2.5-flash-imageで各セクション用の画像を生成
5. **HTML生成**: Markdownと画像を統合してリッチなHTMLを作成

## カスタマイズ

### ブログカレンダー生成のカスタマイズ

`scripts/generate_blog_calendar.py` の プロンプトを編集して、記事の生成ロジックを変更できます。

### HTMLデザインのカスタマイズ

`scripts/create_blog_html.py` の `get_inline_css()` 関数を編集して、デザインをカスタマイズできます。

### 画像生成パラメータの調整

`scripts/generate_blog_images.py` で以下を調整：
- `aspect_ratio`: 画像のアスペクト比（デフォルト: "16:9"）
- `temperature`: 創造性（0.4〜1.0）

## トラブルシューティング

### 画像が生成されない

- Gemini API キーが正しく設定されているか確認
- API制限に達していないか確認（無料枠の上限）
- gemini-2.5-flash-imageモデルがリージョンで利用可能か確認

### index.htmlが読み取れない

- ファイルがリポジトリのルートにあるか確認
- UTF-8エンコードになっているか確認

### キャラクター特徴が抽出されない

- characterフォルダの構造が正しいか確認
- 画像ファイルが PNG または JPEG 形式か確認

## 技術仕様

### 使用API

- **Gemini 2.0 Flash**: テキスト生成、画像分析
- **Gemini 2.5 Flash Image**: 画像生成（Image-to-Image対応）

### 依存パッケージ

- requests: API呼び出し
- beautifulsoup4: HTML解析
- Pillow: 画像処理

## ライセンス

MIT License

## 参考

このプロジェクトは以下のリポジトリを参考にしています：
- [WorkFlow_origin](https://github.com/Getabako/WorkFlow_origin) - Instagram投稿自動化
- [if-juku](https://github.com/Getabako/if-juku) - ホームページサンプル
