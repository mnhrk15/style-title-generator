# プロジェクト概要

## プロジェクト名
style-title-generator (ヘアスタイルタイトルジェネレーター)

## 目的
HotPepper Beauty連動のAIテンプレート生成システム。Google Gemini AIを使用して、ヘアサロンのマーケティング用テンプレート（タイトル、メニュー、コメント、ハッシュタグ）を自動生成する。

## 主な機能
1. **AIテンプレート生成**: Google Gemini 2.5 Flashを使用した高品質なテンプレート生成
2. **HotPepper Beauty連動**: リアルタイムスクレイピングで最新トレンドを反映
3. **特集キーワード機能**: Beauty Selectionに対応した特集キーワード管理
4. **レスポンシブUI**: モバイルからデスクトップまで対応
5. **エクスポート機能**: CSV/TXT形式でのデータ出力

## 技術スタック
- **言語**: Python 3.10以上
- **Webフレームワーク**: FastAPI 0.109.0
- **サーバー**: Uvicorn 0.27.0
- **AI/API**: google-genai >= 1.0.0 (Gemini 2.5 Flash)
- **スクレイピング**: BeautifulSoup4 4.12.3, aiohttp 3.9.1, lxml 5.1.0
- **データ処理**: Pydantic 2.5.3, pydantic-settings 2.1.0
- **セキュリティ**: python-jose 3.3.0, passlib 1.7.4
- **テスト**: pytest 7.4.3, pytest-asyncio 0.21.1, pytest-cov 4.1.0
- **その他**: python-dotenv, jinja2, httpx

## プロジェクト構造
```
style-title-generator/
├── app/                    # アプリケーションコード
│   ├── api/               # APIエンドポイント
│   │   ├── generate.py    # テンプレート生成API
│   │   └── admin.py       # 管理者API
│   ├── core/              # コア機能
│   │   ├── config.py      # 設定管理
│   │   ├── gemini.py      # Gemini APIクライアント
│   │   └── scraper.py     # HotPepperスクレイパー
│   ├── models/            # データモデル
│   │   ├── request.py     # リクエストモデル
│   │   ├── response.py    # レスポンスモデル
│   │   └── feature.py     # 特集キーワードモデル
│   ├── services/          # ビジネスロジック
│   │   ├── template_service.py    # テンプレート生成サービス
│   │   ├── feature_service.py     # 特集キーワードサービス
│   │   └── prompt_builder.py      # プロンプト構築
│   ├── static/            # 静的ファイル（HTML/CSS/JS）
│   └── main.py            # FastAPIアプリケーション
├── data/                  # データファイル
│   ├── features.json      # 特集キーワード
│   └── backups/           # 自動バックアップ
├── docs/                  # ドキュメント
├── tests/                 # テスト
│   ├── test_api.py
│   └── test_services.py
├── .env                   # 環境変数
├── requirements.txt       # Python依存関係
├── pytest.ini             # pytest設定
└── README.md
```

## 環境変数
- `GEMINI_API_KEY`: Gemini APIキー（必須）
- `SECRET_KEY`: セキュリティキー（必須）
- `ADMIN_USERNAME`: 管理者ユーザー名（デフォルト: admin）
- `ADMIN_PASSWORD`: 管理者パスワード（必須）
- `MAX_SCRAPING_PAGES`: 最大スクレイピングページ数（デフォルト: 5）
- `SCRAPING_DELAY`: ページ間の待機時間（デフォルト: 1.0秒）
- `REQUEST_TIMEOUT`: リクエストタイムアウト（デフォルト: 10秒）
- `DEBUG`: デバッグモード（デフォルト: False）
- `LOG_LEVEL`: ログレベル（デフォルト: INFO）
