# 技術スタックとアーキテクチャ

## アーキテクチャパターン
- **フレームワーク**: FastAPI（非同期対応）
- **構造**: レイヤードアーキテクチャ
  - API層 (api/)
  - サービス層 (services/)
  - コア層 (core/)
  - モデル層 (models/)

## 主要コンポーネント

### 1. コア機能 (app/core/)

#### GeminiClient (gemini.py)
- Google Gemini 2.5 Flash APIのクライアント
- メソッド:
  - `__init__()`: クライアント初期化
  - `generate_templates()`: テンプレート生成（非同期）
  - `test_connection()`: 接続テスト
- 設定:
  - Model: gemini-2.5-flash
  - Temperature: 1.0
  - Thinking Budget: 0（高速化設定）
  - Max Output Tokens: 8192

#### HotPepperScraper (scraper.py)
- HotPepper Beautyのスクレイピング
- メソッド:
  - `__init__()`: スクレイパー初期化
  - `scrape_titles()`: タイトル取得（非同期）
  - `scrape_with_retry()`: リトライ付きスクレイピング
- 設定:
  - Base URL: https://beauty.hotpepper.jp/CSP/bt/hairCatalogSearch
  - User Agent: Chrome 120
  - CSSセレクタベース

#### Settings (config.py)
- Pydantic Settingsを使用した設定管理
- 環境変数の自動読み込み（.env）
- 季節キーワードマッピング（SEASON_KEYWORDS）

### 2. データモデル (app/models/)

#### GenerateRequest (request.py)
- テンプレート生成リクエスト

#### Template, GenerateResponse (response.py)
- テンプレートデータ構造
- API レスポンス形式

#### Feature (feature.py)
- 特集キーワードモデル

### 3. サービス層 (app/services/)

#### TemplateService (template_service.py)
- テンプレート生成のビジネスロジック

#### FeatureService (feature_service.py)
- 特集キーワード管理

#### PromptBuilder (prompt_builder.py)
- Gemini用プロンプト構築

### 4. API層 (app/api/)

#### generate.py
- POST /api/generate: テンプレート生成エンドポイント

#### admin.py
- GET /admin/features: 特集キーワード一覧取得
- POST /admin/features: 新規作成
- PUT /admin/features/{id}: 更新
- DELETE /admin/features/{id}: 削除

## データフロー
1. ユーザーがキーワードを入力
2. HotPepperScraperがトレンドを取得
3. PromptBuilderがプロンプトを構築
4. GeminiClientがテンプレートを生成
5. TemplateServiceが結果を整形
6. APIが結果を返却

## 非同期処理
- aiohttpを使用した非同期スクレイピング
- FastAPIの非同期エンドポイント
- Gemini APIの非同期呼び出し
