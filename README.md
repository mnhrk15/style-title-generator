# ヘアスタイルタイトルジェネレーター

HotPepper Beauty連動のAIテンプレート生成システムです。Google Gemini AIを使用して、ヘアサロンのマーケティング用テンプレート（タイトル、メニュー、コメント、ハッシュタグ）を自動生成します。

## 🌟 主な機能

- **AIテンプレート生成**: Google Gemini 2.5 Flashを使用した高品質なテンプレート生成
- **HotPepper Beauty連動**: リアルタイムスクレイピングで最新トレンドを反映
- **特集キーワード機能**: Beauty Selectionに対応した特集キーワード管理
- **レスポンシブUI**: モバイルからデスクトップまで対応
- **エクスポート機能**: CSV/TXT形式でのデータ出力

## 📋 要件

- Python 3.10以上
- Google Gemini API キー

## 🚀 クイックスタート

### 1. リポジトリのクローン

```bash
git clone <repository-url>
cd style-title-generator
```

### 2. 仮想環境の作成と有効化

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 4. 環境変数の設定

```bash
cp .env.example .env
```

`.env`ファイルを編集して、以下の環境変数を設定してください：

```env
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_secret_key_here
ADMIN_PASSWORD=your_admin_password
```

**Gemini APIキーの取得方法**:
1. [Google AI Studio](https://makersuite.google.com/app/apikey)にアクセス
2. 「Create API Key」をクリック
3. 生成されたAPIキーをコピーして`.env`に設定

### 5. アプリケーションの起動

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

ブラウザで http://localhost:8000 にアクセスしてください。

## 📁 プロジェクト構造

```
style-title-generator/
├── app/
│   ├── api/              # APIエンドポイント
│   ├── core/             # コア機能（スクレイピング、Gemini API）
│   ├── models/           # データモデル
│   ├── services/         # ビジネスロジック
│   ├── utils/            # ユーティリティ
│   ├── static/           # 静的ファイル（HTML/CSS/JS）
│   └── main.py           # FastAPIアプリケーション
├── data/                 # データファイル
│   ├── features.json     # 特集キーワード
│   └── backups/          # 自動バックアップ
├── docs/                 # ドキュメント
├── tests/                # テスト
├── .env.example          # 環境変数テンプレート
├── requirements.txt      # Python依存関係
└── README.md
```

## 🔧 API仕様

### テンプレート生成

```http
POST /api/generate
Content-Type: application/json

{
  "keyword": "小顔",
  "gender": "ladies",
  "season": "spring",
  "count": 20
}
```

### 特集キーワード管理

- `GET /admin/features` - 一覧取得
- `POST /admin/features` - 新規作成
- `PUT /admin/features/{id}` - 更新
- `DELETE /admin/features/{id}` - 削除

詳細なAPI仕様は http://localhost:8000/docs で確認できます。

## 🧪 テスト

```bash
pytest
```

カバレッジ付きでテストを実行：

```bash
pytest --cov=app --cov-report=html
```

## 🌐 デプロイ

### Renderへのデプロイ

1. [Render](https://render.com/)でアカウント作成
2. 「New Web Service」を選択
3. GitHubリポジトリを接続
4. 環境変数を設定：
   - `GEMINI_API_KEY`
   - `ADMIN_PASSWORD`
5. デプロイ実行

`render.yaml`が自動的に読み込まれます。

## 📝 使い方

### 1. 基本的な使用方法

1. キーワードを入力（例: 「小顔」「韓国風」）
2. 性別を選択（レディース/メンズ）
3. オプションで季節を選択
4. 生成数を指定（1-50件）
5. 「生成開始」ボタンをクリック

### 2. 特集キーワードの使用

1. 性別を選択すると、対応する特集キーワードボタンが表示されます
2. ボタンをクリックすると、キーワードが自動入力されます
3. 特集の掲載条件が自動的に適用されます

### 3. 結果の活用

- **フィールドごとコピー**: 各フィールド右上のコピーボタン
- **カードごとコピー**: カード右上のコピーボタン
- **全件コピー**: 結果エリア上部のコピーボタン
- **CSV/TXT出力**: エクスポートボタンからダウンロード

## ⚙️ 設定

### スクレイピング設定

`.env`ファイルで以下の設定が可能です：

```env
MAX_SCRAPING_PAGES=5      # 最大スクレイピングページ数
SCRAPING_DELAY=1.0        # ページ間の待機時間（秒）
REQUEST_TIMEOUT=10        # リクエストタイムアウト（秒）
```

### Gemini API設定

デフォルト設定は`app/core/config.py`で変更できます：

```python
GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_TEMPERATURE = 1.0
GEMINI_THINKING_BUDGET = 0  # 高速化設定
```

## 🐛 トラブルシューティング

### スクレイピングが失敗する

- HotPepper BeautyのHTML構造が変更された可能性があります
- CSSセレクタを確認・更新してください（`app/core/config.py`）

### Gemini APIエラー

- APIキーが正しく設定されているか確認してください
- APIの使用量制限に達していないか確認してください
- [Google AI Studio](https://makersuite.google.com/)で状態を確認

### 生成されたテンプレートが指定数と異なる

- Gemini APIが指定数を返さない場合があります
- プロンプトを調整するか、リトライしてください

## 📄 ライセンス

This project is licensed under the MIT License.

## 🤝 貢献

プルリクエストを歓迎します！大きな変更の場合は、まずissueを開いて変更内容を議論してください。

## 📧 サポート

問題が発生した場合は、GitHubのissueを作成してください。

---

**Built with ❤️ using FastAPI and Google Gemini AI**
