# ヘアサロンマーケティング用AIテンプレート生成アプリ 実装計画書

## 文書情報
- **作成日**: 2025年11月15日
- **バージョン**: 1.0
- **関連文書**: [要件定義書](./requirements_definition.md)
- **プロジェクト名**: ヘアスタイルタイトルジェネレーター

---

## 目次
1. [実装概要](#1-実装概要)
2. [技術スタック詳細](#2-技術スタック詳細)
3. [開発フェーズと優先順位](#3-開発フェーズと優先順位)
4. [詳細実装計画](#4-詳細実装計画)
5. [API設計](#5-api設計)
6. [データモデル設計](#6-データモデル設計)
7. [フロントエンド実装](#7-フロントエンド実装)
8. [テスト計画](#8-テスト計画)
9. [デプロイ計画](#9-デプロイ計画)
10. [リスクと対策](#10-リスクと対策)

---

## 1. 実装概要

### 1.1 プロジェクト構造
```
style-title-generator/
├── app/                          # バックエンドアプリケーション
│   ├── __init__.py
│   ├── main.py                   # FastAPIアプリケーションエントリーポイント
│   ├── api/                      # APIエンドポイント
│   │   ├── __init__.py
│   │   ├── generate.py           # テンプレート生成API
│   │   └── admin.py              # 管理画面API
│   ├── core/                     # コア機能
│   │   ├── __init__.py
│   │   ├── config.py             # 設定管理
│   │   ├── gemini.py             # Gemini API統合
│   │   └── scraper.py            # スクレイピング機能
│   ├── models/                   # データモデル
│   │   ├── __init__.py
│   │   ├── request.py            # リクエストモデル
│   │   ├── response.py           # レスポンスモデル
│   │   └── feature.py            # 特集キーワードモデル
│   ├── services/                 # ビジネスロジック
│   │   ├── __init__.py
│   │   ├── template_service.py   # テンプレート生成サービス
│   │   ├── feature_service.py    # 特集キーワード管理
│   │   └── prompt_builder.py     # プロンプト構築
│   ├── utils/                    # ユーティリティ
│   │   ├── __init__.py
│   │   ├── validators.py         # バリデーション
│   │   ├── logger.py             # ログ設定
│   │   └── exceptions.py         # カスタム例外
│   └── static/                   # 静的ファイル
│       ├── css/
│       │   └── styles.css
│       ├── js/
│       │   ├── app.js
│       │   ├── api-client.js
│       │   ├── ui-manager.js
│       │   └── utils.js
│       └── index.html
├── data/                         # データファイル
│   ├── features.json             # 特集キーワードデータ
│   └── backups/                  # 自動バックアップ
├── tests/                        # テストコード
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_scraper.py
│   ├── test_gemini.py
│   └── test_services.py
├── .env                          # 環境変数（Git除外）
├── .env.example                  # 環境変数テンプレート
├── .gitignore
├── requirements.txt              # Python依存関係
├── pytest.ini                    # pytest設定
├── README.md
└── render.yaml                   # Renderデプロイ設定
```

### 1.2 開発環境セットアップ手順
```bash
# 1. リポジトリのクローン（既存の場合はスキップ）
# git clone <repository-url>
cd style-title-generator

# 2. 仮想環境の作成
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 依存関係のインストール
pip install -r requirements.txt

# 4. 環境変数の設定
cp .env.example .env
# .envファイルを編集してGEMINI_API_KEYを設定

# 5. データディレクトリの作成
mkdir -p data/backups

# 6. 初期データの作成
# features.jsonの初期データを作成

# 7. 開発サーバーの起動
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 2. 技術スタック詳細

### 2.1 バックエンド技術

#### 2.1.1 FastAPI (0.109.0)
**選定理由**:
- 非同期処理のネイティブサポート（スクレイピングに最適）
- 自動API ドキュメント生成（Swagger UI / ReDoc）
- Pydanticによる型安全性とバリデーション
- 高速なパフォーマンス

**主要な使用機能**:
- `@app.post()`, `@app.get()`: エンドポイント定義
- `BackgroundTasks`: 非同期タスク処理
- `Depends`: 依存性注入
- `HTTPException`: エラーハンドリング

#### 2.1.2 Google Generative AI SDK (最新版)
**API仕様**:
```python
from google import genai
from google.genai import types

client = genai.Client(api_key=settings.GEMINI_API_KEY)

response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=prompt,
    config=types.GenerateContentConfig(
        temperature=1.0,
        top_p=0.95,
        top_k=40,
        max_output_tokens=8192,
        thinking_config=types.ThinkingConfig(
            thinking_budget=0  # 高速化設定
        )
    )
)
```

**重要な設定**:
- `thinking_budget=0`: 推論トークンを無効化し、レスポンス速度を最適化
- `temperature=1.0`: 創造性とバリエーションのバランス
- `max_output_tokens=8192`: 十分なトークン数を確保

#### 2.1.3 BeautifulSoup4 + aiohttp
**スクレイピング実装**:
```python
import aiohttp
from bs4 import BeautifulSoup
from typing import List

async def scrape_titles(keyword: str, gender: str) -> List[str]:
    """非同期でHotPepper Beautyからタイトルを収集"""
    base_url = "https://beauty.hotpepper.jp/CSP/bt/hairCatalogSearch"
    gender_path = "ladys" if gender == "ladies" else "mens"

    titles = []
    async with aiohttp.ClientSession() as session:
        for page in range(1, settings.MAX_SCRAPING_PAGES + 1):
            url = f"{base_url}/{gender_path}/condtion/?keyword={keyword}&pn={page}"

            try:
                async with session.get(url, timeout=settings.REQUEST_TIMEOUT) as response:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'lxml')

                    # タイトル抽出
                    title_elements = soup.select(
                        '#jsiHoverAlphaLayerScope > li > div.mT5 > a > p > span'
                    )
                    titles.extend([el.get_text(strip=True) for el in title_elements])

                    # 次ページボタンの存在確認
                    next_button = soup.select_one(
                        '#searchList > div:nth-child(2) > div.pT5.pr.cFix > div > ul > li.pa.top0.right0.afterPage > a'
                    )
                    if not next_button:
                        break

                    # レート制限対策
                    await asyncio.sleep(settings.SCRAPING_DELAY)

            except asyncio.TimeoutError:
                logger.warning(f"Timeout on page {page}")
                break
            except Exception as e:
                logger.error(f"Error scraping page {page}: {e}")
                break

    return titles
```

### 2.2 フロントエンド技術

#### 2.2.1 Vanilla JavaScript (ES6+)
**モジュール構成**:
- `app.js`: メインアプリケーションロジック
- `api-client.js`: API通信処理
- `ui-manager.js`: UI状態管理とレンダリング
- `utils.js`: ユーティリティ関数

**主要機能**:
- `async/await`: 非同期処理
- `Fetch API`: HTTPリクエスト
- `localStorage`: クライアントサイドストレージ
- ES6モジュール: コードの分離と再利用

#### 2.2.2 Tailwind CSS
**選定理由**:
- ユーティリティファーストのアプローチ
- カスタマイズ性が高い
- 軽量で高速
- レスポンシブデザインが容易

**CDN使用**:
```html
<script src="https://cdn.tailwindcss.com"></script>
```

---

## 3. 開発フェーズと優先順位

### フェーズ1: 基盤構築（Week 1-2）
**優先度: 最高**

#### 3.1 プロジェクト初期化
- [ ] プロジェクト構造の作成
- [ ] 依存関係のインストール
- [ ] 環境変数の設定
- [ ] Git設定とGitignore

#### 3.2 基本設定
- [ ] FastAPIアプリケーションの初期化
- [ ] ロギング設定
- [ ] 環境変数管理（python-dotenv）
- [ ] CORS設定

#### 3.3 データモデル定義
- [ ] Pydanticモデルの作成
  - GenerateRequest
  - GenerateResponse
  - FeatureKeyword
  - Template

---

### フェーズ2: コア機能実装（Week 3-4）
**優先度: 最高**

#### 3.4 スクレイピング機能
- [ ] 非同期スクレイピング関数の実装
- [ ] エラーハンドリングとリトライロジック
- [ ] レート制限対策
- [ ] ユニットテストの作成

#### 3.5 Gemini API統合
- [ ] Google Gen AI SDKの統合
- [ ] プロンプトビルダーの実装
- [ ] レスポンスパース処理
- [ ] エラーハンドリング

#### 3.6 テンプレート生成サービス
- [ ] 生成ロジックの実装
- [ ] 特集キーワード処理
- [ ] 季節指定処理
- [ ] バリデーション

---

### フェーズ3: API開発（Week 5-6）
**優先度: 高**

#### 3.7 生成APIエンドポイント
- [ ] `POST /api/generate` の実装
- [ ] 進捗ストリーミング対応（オプション）
- [ ] エラーレスポンス標準化
- [ ] APIドキュメント作成

#### 3.8 管理APIエンドポイント
- [ ] `GET /admin/features`: 特集キーワード一覧
- [ ] `POST /admin/features`: 新規追加
- [ ] `GET /admin/features/{id}`: 詳細取得
- [ ] `PUT /admin/features/{id}`: 更新
- [ ] `DELETE /admin/features/{id}`: 削除

---

### フェーズ4: フロントエンド開発（Week 7-9）
**優先度: 高**

#### 3.9 基本UI構築
- [ ] HTML構造の作成
- [ ] Tailwind CSSによるスタイリング
- [ ] レスポンシブデザイン対応

#### 3.10 入力フォーム
- [ ] キーワード入力
- [ ] 性別選択（ラジオボタン）
- [ ] 季節選択（ドロップダウン）
- [ ] 生成数入力
- [ ] 特集キーワードボタン

#### 3.11 結果表示
- [ ] カード形式の表示
- [ ] ページネーション
- [ ] インライン編集機能
- [ ] リアルタイム文字数カウンター

#### 3.12 コピー・エクスポート機能
- [ ] フィールドごとコピー
- [ ] カードごとコピー
- [ ] 全件一括コピー
- [ ] CSV/TXTエクスポート

---

### フェーズ5: 管理画面開発（Week 10-11）
**優先度: 中**

#### 3.13 管理画面UI
- [ ] 一覧画面
- [ ] 新規追加/編集フォーム
- [ ] 削除確認ダイアログ
- [ ] バリデーション表示

#### 3.14 CRUD機能
- [ ] 一覧表示とフィルタリング
- [ ] 新規追加処理
- [ ] 編集処理
- [ ] 削除処理
- [ ] 有効/無効切り替え

---

### フェーズ6: テストとデバッグ（Week 12-13）
**優先度: 高**

#### 3.15 バックエンドテスト
- [ ] ユニットテスト（pytest）
- [ ] 統合テスト
- [ ] スクレイピングテスト
- [ ] API エンドポイントテスト

#### 3.16 フロントエンドテスト
- [ ] ブラウザテスト（Chrome, Firefox, Safari）
- [ ] レスポンシブテスト
- [ ] UIインタラクションテスト

#### 3.17 E2Eテスト
- [ ] ユーザーフロー全体のテスト
- [ ] エラーハンドリングの確認

---

### フェーズ7: デプロイと本番化（Week 14）
**優先度: 最高**

#### 3.18 Renderデプロイ
- [ ] render.yamlの設定
- [ ] 環境変数の設定
- [ ] ビルドとデプロイ
- [ ] 動作確認

#### 3.19 本番環境設定
- [ ] ログ監視設定
- [ ] パフォーマンス監視
- [ ] エラー監視

---

## 4. 詳細実装計画

### 4.1 環境設定ファイル

#### 4.1.1 `.env.example`
```env
# Gemini API
GEMINI_API_KEY=your_gemini_api_key_here

# Security
SECRET_KEY=your_secret_key_here

# Scraping Settings
MAX_SCRAPING_PAGES=5
SCRAPING_DELAY=1.0
REQUEST_TIMEOUT=10

# Admin Credentials
ADMIN_USERNAME=admin
ADMIN_PASSWORD=change_this_password

# Application Settings
DEBUG=False
LOG_LEVEL=INFO
```

#### 4.1.2 `requirements.txt`
```txt
# Web Framework
fastapi==0.109.0
uvicorn[standard]==0.27.0
python-multipart==0.0.6

# AI/API
google-genai>=1.0.0

# Web Scraping
beautifulsoup4==4.12.3
aiohttp==3.9.1
lxml==5.1.0

# Data Processing
pydantic==2.5.3
pydantic-settings==2.1.0

# Configuration
python-dotenv==1.0.0

# Security
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4

# Utils
jinja2==3.1.3

# Development
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0
httpx==0.25.2
```

---

### 4.2 コア機能実装

#### 4.2.1 `app/core/config.py`
```python
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """アプリケーション設定"""

    # API Keys
    GEMINI_API_KEY: str

    # Security
    SECRET_KEY: str
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str

    # Scraping
    MAX_SCRAPING_PAGES: int = 5
    SCRAPING_DELAY: float = 1.0
    REQUEST_TIMEOUT: int = 10

    # Application
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # HotPepper URLs
    HOTPEPPER_BASE_URL: str = "https://beauty.hotpepper.jp/CSP/bt/hairCatalogSearch"

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

#### 4.2.2 `app/core/gemini.py`
```python
from google import genai
from google.genai import types
from typing import List, Dict
import json
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

class GeminiClient:
    """Gemini API クライアント"""

    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model = 'gemini-2.5-flash'

    async def generate_templates(
        self,
        prompt: str,
        count: int = 20
    ) -> List[Dict[str, any]]:
        """
        AIテンプレートを生成

        Args:
            prompt: 生成用プロンプト
            count: 生成数

        Returns:
            生成されたテンプレートのリスト

        Raises:
            GeminiAPIError: API呼び出し失敗時
        """
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=1.0,
                    top_p=0.95,
                    top_k=40,
                    max_output_tokens=8192,
                    thinking_config=types.ThinkingConfig(
                        thinking_budget=0  # 高速化
                    ),
                    response_mime_type='application/json'
                )
            )

            # レスポンスのパース
            templates = json.loads(response.text)

            # バリデーション
            if not isinstance(templates, list):
                raise ValueError("Response is not a list")

            logger.info(f"Generated {len(templates)} templates")
            return templates[:count]  # 指定数まで

        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error: {e}")
            raise GeminiAPIError(f"Failed to parse response: {e}")
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise GeminiAPIError(f"API call failed: {e}")

class GeminiAPIError(Exception):
    """Gemini API エラー"""
    pass
```

#### 4.2.3 `app/core/scraper.py`
```python
import aiohttp
import asyncio
from bs4 import BeautifulSoup
from typing import List
from urllib.parse import quote
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

class HotPepperScraper:
    """HotPepper Beauty スクレイパー"""

    TITLE_SELECTOR = '#jsiHoverAlphaLayerScope > li > div.mT5 > a > p > span'
    NEXT_PAGE_SELECTOR = '#searchList > div:nth-child(2) > div.pT5.pr.cFix > div > ul > li.pa.top0.right0.afterPage > a'

    def __init__(self):
        self.base_url = settings.HOTPEPPER_BASE_URL
        self.max_pages = settings.MAX_SCRAPING_PAGES
        self.delay = settings.SCRAPING_DELAY
        self.timeout = settings.REQUEST_TIMEOUT

    async def scrape_titles(
        self,
        keyword: str,
        gender: str
    ) -> List[str]:
        """
        タイトルを収集

        Args:
            keyword: 検索キーワード
            gender: 性別（ladies/mens）

        Returns:
            タイトルのリスト
        """
        gender_path = "ladys" if gender == "ladies" else "mens"
        encoded_keyword = quote(keyword)
        titles = []

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        async with aiohttp.ClientSession(headers=headers) as session:
            for page in range(1, self.max_pages + 1):
                url = f"{self.base_url}/{gender_path}/condtion/"
                params = {'keyword': keyword, 'pn': page}

                try:
                    async with session.get(
                        url,
                        params=params,
                        timeout=aiohttp.ClientTimeout(total=self.timeout)
                    ) as response:

                        if response.status != 200:
                            logger.warning(f"HTTP {response.status} on page {page}")
                            break

                        html = await response.text()
                        soup = BeautifulSoup(html, 'lxml')

                        # タイトル抽出
                        title_elements = soup.select(self.TITLE_SELECTOR)
                        page_titles = [el.get_text(strip=True) for el in title_elements]
                        titles.extend(page_titles)

                        logger.info(f"Page {page}: Found {len(page_titles)} titles")

                        # 次ページボタンの確認
                        next_button = soup.select_one(self.NEXT_PAGE_SELECTOR)
                        if not next_button:
                            logger.info("No more pages available")
                            break

                        # レート制限対策
                        await asyncio.sleep(self.delay)

                except asyncio.TimeoutError:
                    logger.warning(f"Timeout on page {page}")
                    break
                except Exception as e:
                    logger.error(f"Error scraping page {page}: {e}")
                    break

        logger.info(f"Total titles scraped: {len(titles)}")
        return titles

class ScrapingError(Exception):
    """スクレイピングエラー"""
    pass
```

---

### 4.3 プロンプト構築サービス

#### 4.3.1 `app/services/prompt_builder.py`
```python
from typing import List, Optional, Dict
from app.models.feature import FeatureKeyword

class PromptBuilder:
    """プロンプト構築サービス"""

    # 季節キーワードマッピング
    SEASON_KEYWORDS = {
        "spring": ["春カラー", "桜カラー", "ピンク系", "フェミニン"],
        "rainy": ["まとまり", "湿気対策", "スタイリング簡単"],
        "summer": ["夏カラー", "爽やか", "涼しげ", "透明感"],
        "autumn": ["秋カラー", "落ち着き", "大人っぽい", "ブラウン系"],
        "winter": ["冬カラー", "艶感", "上品", "ダーク系"],
        "yearend": ["パーティー", "華やか", "特別感", "イメチェン"]
    }

    def build_prompt(
        self,
        keyword: str,
        gender: str,
        scraped_titles: List[str],
        count: int = 20,
        season: Optional[str] = None,
        feature: Optional[FeatureKeyword] = None
    ) -> str:
        """
        生成用プロンプトを構築

        Args:
            keyword: キーワード
            gender: 性別
            scraped_titles: スクレイピングしたタイトル
            count: 生成数
            season: 季節（オプション）
            feature: 特集キーワード（オプション）

        Returns:
            構築されたプロンプト
        """
        # ペルソナ定義
        persona = self._build_persona(gender)

        # タスク定義
        task = self._build_task(keyword, count)

        # 動的指示
        dynamic_instructions = self._build_dynamic_instructions(
            keyword, season, feature
        )

        # 参考データ
        reference_data = self._build_reference_data(scraped_titles)

        # 生成ガイドライン
        guidelines = self._build_guidelines(gender)

        # 出力形式
        output_format = self._build_output_format()

        # 統合
        prompt = f"""
{persona}

{task}

{dynamic_instructions}

{reference_data}

{guidelines}

{output_format}
"""
        return prompt

    def _build_persona(self, gender: str) -> str:
        """ペルソナ定義"""
        if gender == "ladies":
            return """
あなたは日本のレディース美容トレンドに詳しく、魅力的なコピーライティングが得意な
プロのマーケターです。HotPepper Beautyの人気サロンで使われる効果的なキャッチコピーの
特徴を熟知しています。
"""
        else:
            return """
あなたは日本のメンズ美容トレンドに詳しく、魅力的なコピーライティングが得意な
プロのマーケターです。HotPepper Beautyの人気サロンで使われる効果的なキャッチコピーの
特徴を熟知しています。
"""

    def _build_task(self, keyword: str, count: int) -> str:
        """タスク定義"""
        return f"""
# タスク
ヘアサロンのマーケティング用テンプレートを{count}件生成してください。

【最重要ルール】
生成する「タイトル」には、入力されたキーワード「{keyword}」を含め、
合計で「必ず5つ以上」のキーワード（例: ブリーチなし、20代30代、韓国風など）を
盛り込むことが厳格に要求されます。
"""

    def _build_dynamic_instructions(
        self,
        keyword: str,
        season: Optional[str],
        feature: Optional[FeatureKeyword]
    ) -> str:
        """動的指示"""
        instructions = []

        # 特集キーワード処理
        if feature:
            instructions.append(f"""
【重要】特集掲載条件の厳守
以下の掲載条件を絶対に満たしてください:
{feature.condition}

この条件は最優先事項として考慮してください。
""")

        # 季節指定処理
        if season and season in self.SEASON_KEYWORDS:
            season_kws = ", ".join(self.SEASON_KEYWORDS[season])
            instructions.append(f"""
【季節指定】
ユーザー指定の「{season}」を強く意識し、全ての要素にその季節感を
反映させてください。

季節関連キーワード例: {season_kws}
タイトルに1つ以上の季節キーワードを含めてください。
""")
        else:
            instructions.append("""
特定のシーズン指定はありません。
""")

        return "\n".join(instructions)

    def _build_reference_data(self, scraped_titles: List[str]) -> str:
        """参考データ"""
        # 最大50件まで使用
        titles_sample = scraped_titles[:50]
        titles_text = "\n".join([f"- {title}" for title in titles_sample])

        return f"""
# 参考データ（HotPepper Beautyの実例）
以下は実際のヘアスタイルタイトルの例です。これらのスタイルやパターンを参考にしてください:

{titles_text}
"""

    def _build_guidelines(self, gender: str) -> str:
        """生成ガイドライン"""
        if gender == "ladies":
            title_example = "◎小顔×韓国風◎20代30代×くびれヘア×ブリーチなし"
            menu_example = "カット+イルミナカラー+サロントリートメント+前髪カット込み"
            comment_example = """小顔効果抜群の韓国風くびれヘアで、輪郭をカバーしながらトレンド感もバッチリ！
ブリーチなしでダメージレスなのに、透明感あふれる仕上がりに。
20代30代の大人女性に大人気のスタイルです。"""
            hashtag_example = '["小顔ヘア", "韓国風ヘア", "くびれヘア", "ブリーチなし", "イルミナカラー", "20代", "30代", "透明感カラー"]'
        else:
            title_example = "◎王道×ビジネス◎20代30代×ツーブロック×刈り上げ"
            menu_example = "カット+ツーブロック+スタイリング+眉カット込み"
            comment_example = """ビジネスシーンでも好印象な王道ツーブロックスタイル。
刈り上げでスッキリ爽やかな印象に。スタイリングも簡単で、
忙しい朝でも決まる！20代30代の働く男性に最適です。"""
            hashtag_example = '["ツーブロック", "刈り上げ", "ビジネスヘア", "メンズヘア", "20代", "30代", "爽やかヘア", "簡単スタイリング"]'

        return f"""
# 生成ガイドライン

## タイトル（27-30文字）
**ルール**:
- 5つ以上のキーワード必須
- 強調に「◎」、並列に「×」を使用
- ターゲット層を明示（例: 20代30代）
- 固有名詞（サロン名など）は禁止
- 文字数: 27-30文字（厳密に近づける）

**良い例**:
{title_example}

## メニュー（45-50文字）
**ルール**:
- 具体的な施術内容をすべて含める
- 付加価値（○○込み）を提案
- トレンド施術名を使用
- 文字数: 45-50文字

**良い例**:
{menu_example}

## コメント（90-120文字）
**ルール**:
- 施術による具体的な効果を提示
- 悩みの解決策を明示
- 文字数: 90-120文字（厳守）

**良い例**:
{comment_example}

## ハッシュタグ（7-10個、各20文字以内）
**ルール**:
- トレンドや施術内容に関連
- 「#」を含めず文字列配列で出力
- 各ワード20文字以内
- 7-10個を目安

**良い例**:
{hashtag_example}
"""

    def _build_output_format(self) -> str:
        """出力形式"""
        return """
# 出力形式

**JSON形式（厳格）**:
純粋なJSON配列のみを出力してください。
マークダウンのコードブロック（```）や追加の説明文は一切含めないでください。

[
  {
    "title": "【タイトル】",
    "menu": "【メニュー】",
    "comment": "【コメント】",
    "hashtag": ["タグ1", "タグ2", "タグ3", ...]
  },
  ...
]
"""
```

---

## 5. API設計

### 5.1 テンプレート生成API

#### エンドポイント
```
POST /api/generate
```

#### リクエストボディ
```json
{
  "keyword": "小顔",
  "gender": "ladies",
  "season": "spring",
  "count": 20
}
```

#### レスポンス（成功）
```json
{
  "status": "success",
  "data": {
    "templates": [
      {
        "title": "◎小顔×韓国風◎20代30代×くびれヘア×ブリーチなし",
        "menu": "カット+イルミナカラー+サロントリートメント+前髪カット込み",
        "comment": "小顔効果抜群の韓国風くびれヘアで...",
        "hashtag": ["小顔ヘア", "韓国風ヘア", "くびれヘア"]
      }
    ],
    "count": 20,
    "scraped_titles_count": 150,
    "generation_time": 12.5
  }
}
```

#### 実装
```python
# app/api/generate.py

from fastapi import APIRouter, HTTPException
from app.models.request import GenerateRequest
from app.models.response import GenerateResponse
from app.services.template_service import TemplateService
import time

router = APIRouter(prefix="/api", tags=["generate"])

@router.post("/generate", response_model=GenerateResponse)
async def generate_templates(request: GenerateRequest):
    """
    AIテンプレートを生成
    """
    start_time = time.time()

    try:
        service = TemplateService()
        templates = await service.generate(
            keyword=request.keyword,
            gender=request.gender,
            season=request.season,
            count=request.count
        )

        generation_time = time.time() - start_time

        return GenerateResponse(
            status="success",
            data={
                "templates": templates,
                "count": len(templates),
                "generation_time": generation_time
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

---

### 5.2 管理API

#### 5.2.1 特集キーワード一覧取得
```
GET /admin/features
```

#### 5.2.2 特集キーワード新規追加
```
POST /admin/features
```

#### 5.2.3 特集キーワード更新
```
PUT /admin/features/{id}
```

#### 5.2.4 特集キーワード削除
```
DELETE /admin/features/{id}
```

---

## 6. データモデル設計

### 6.1 リクエストモデル

```python
# app/models/request.py

from pydantic import BaseModel, Field, validator
from typing import Optional

class GenerateRequest(BaseModel):
    """テンプレート生成リクエスト"""

    keyword: str = Field(..., min_length=1, max_length=100)
    gender: str = Field(..., pattern="^(ladies|mens)$")
    season: Optional[str] = Field(
        None,
        pattern="^(spring|rainy|summer|autumn|winter|yearend)$"
    )
    count: int = Field(20, ge=1, le=50)

    @validator('keyword')
    def keyword_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Keyword cannot be empty')
        return v.strip()
```

### 6.2 レスポンスモデル

```python
# app/models/response.py

from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class Template(BaseModel):
    """テンプレート"""
    title: str
    menu: str
    comment: str
    hashtag: List[str]

class GenerateResponseData(BaseModel):
    """生成レスポンスデータ"""
    templates: List[Template]
    count: int
    scraped_titles_count: Optional[int] = 0
    generation_time: float

class GenerateResponse(BaseModel):
    """生成レスポンス"""
    status: str
    data: GenerateResponseData
```

### 6.3 特集キーワードモデル

```python
# app/models/feature.py

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class FeatureKeyword(BaseModel):
    """特集キーワード"""

    id: str = Field(..., description="一意識別子")
    name: str = Field(..., min_length=1, max_length=50)
    keyword: str = Field(..., min_length=1, max_length=30)
    gender: str = Field(..., pattern="^(ladies|mens|both)$")
    condition: str = Field(..., min_length=1, max_length=500)
    enabled: bool = True
    created_at: datetime
    updated_at: datetime

class FeatureKeywordCreate(BaseModel):
    """特集キーワード作成"""
    name: str
    keyword: str
    gender: str
    condition: str
    enabled: bool = True

class FeatureKeywordUpdate(BaseModel):
    """特集キーワード更新"""
    name: Optional[str] = None
    keyword: Optional[str] = None
    gender: Optional[str] = None
    condition: Optional[str] = None
    enabled: Optional[bool] = None
```

---

## 7. フロントエンド実装

### 7.1 HTML構造

```html
<!-- app/static/index.html -->

<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ヘアサロンAIテンプレート生成</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50">
    <!-- ヘッダー -->
    <header class="bg-white shadow">
        <div class="max-w-7xl mx-auto py-6 px-4">
            <h1 class="text-3xl font-bold text-gray-900">
                ヘアサロンAIテンプレート生成
            </h1>
        </div>
    </header>

    <!-- メインコンテンツ -->
    <main class="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <!-- 入力フォーム -->
        <div class="bg-white shadow rounded-lg p-6 mb-6">
            <form id="generateForm">
                <!-- 特集キーワードボタン -->
                <div id="featureKeywords" class="mb-4"></div>

                <!-- キーワード入力 -->
                <div class="mb-4">
                    <label class="block text-sm font-medium text-gray-700 mb-2">
                        キーワード
                    </label>
                    <input
                        type="text"
                        id="keyword"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md"
                        required
                    />
                </div>

                <!-- 性別選択 -->
                <div class="mb-4">
                    <label class="block text-sm font-medium text-gray-700 mb-2">
                        性別
                    </label>
                    <div class="flex gap-4">
                        <label class="inline-flex items-center">
                            <input type="radio" name="gender" value="ladies" checked />
                            <span class="ml-2">レディース</span>
                        </label>
                        <label class="inline-flex items-center">
                            <input type="radio" name="gender" value="mens" />
                            <span class="ml-2">メンズ</span>
                        </label>
                    </div>
                </div>

                <!-- 季節選択 -->
                <div class="mb-4">
                    <label class="block text-sm font-medium text-gray-700 mb-2">
                        季節
                    </label>
                    <select
                        id="season"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md"
                    >
                        <option value="">指定なし</option>
                        <option value="spring">春</option>
                        <option value="rainy">梅雨</option>
                        <option value="summer">夏</option>
                        <option value="autumn">秋</option>
                        <option value="winter">冬</option>
                        <option value="yearend">年末年始</option>
                    </select>
                </div>

                <!-- 生成数 -->
                <div class="mb-4">
                    <label class="block text-sm font-medium text-gray-700 mb-2">
                        生成数
                    </label>
                    <input
                        type="number"
                        id="count"
                        value="20"
                        min="1"
                        max="50"
                        class="w-full px-3 py-2 border border-gray-300 rounded-md"
                    />
                </div>

                <!-- 生成ボタン -->
                <button
                    type="submit"
                    class="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700"
                >
                    生成開始
                </button>
            </form>
        </div>

        <!-- ローディング -->
        <div id="loading" class="hidden">
            <div class="bg-white shadow rounded-lg p-6">
                <div class="flex items-center justify-center">
                    <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
                </div>
                <p id="loadingStatus" class="text-center mt-4 text-gray-600"></p>
            </div>
        </div>

        <!-- 結果表示 -->
        <div id="results" class="hidden">
            <!-- エクスポートボタン -->
            <div class="mb-4 flex gap-2">
                <button id="copyAllBtn" class="px-4 py-2 bg-green-600 text-white rounded-md">
                    全件コピー
                </button>
                <button id="exportCsvBtn" class="px-4 py-2 bg-gray-600 text-white rounded-md">
                    CSV出力
                </button>
                <button id="exportTxtBtn" class="px-4 py-2 bg-gray-600 text-white rounded-md">
                    TXT出力
                </button>
            </div>

            <!-- テンプレートカード -->
            <div id="templateCards"></div>

            <!-- ページネーション -->
            <div id="pagination" class="mt-6"></div>
        </div>
    </main>

    <script type="module" src="/static/js/app.js"></script>
</body>
</html>
```

### 7.2 JavaScript実装

```javascript
// app/static/js/app.js

import { APIClient } from './api-client.js';
import { UIManager } from './ui-manager.js';

class App {
    constructor() {
        this.api = new APIClient();
        this.ui = new UIManager();
        this.templates = [];

        this.init();
    }

    init() {
        // イベントリスナー設定
        document.getElementById('generateForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleGenerate();
        });

        // 性別変更時に特集キーワードを更新
        document.querySelectorAll('input[name="gender"]').forEach(radio => {
            radio.addEventListener('change', () => {
                this.ui.updateFeatureKeywords(radio.value);
            });
        });

        // 特集キーワード読み込み
        this.loadFeatureKeywords();
    }

    async loadFeatureKeywords() {
        try {
            const features = await this.api.getFeatureKeywords();
            this.ui.renderFeatureKeywords(features);
        } catch (error) {
            console.error('Failed to load feature keywords:', error);
        }
    }

    async handleGenerate() {
        const formData = {
            keyword: document.getElementById('keyword').value,
            gender: document.querySelector('input[name="gender"]:checked').value,
            season: document.getElementById('season').value || null,
            count: parseInt(document.getElementById('count').value)
        };

        // バリデーション
        if (!formData.keyword.trim()) {
            alert('キーワードを入力してください');
            return;
        }

        // ローディング表示
        this.ui.showLoading();

        try {
            const response = await this.api.generateTemplates(formData);
            this.templates = response.data.templates;

            // 結果表示
            this.ui.hideLoading();
            this.ui.showResults(this.templates);

        } catch (error) {
            this.ui.hideLoading();
            alert(`生成に失敗しました: ${error.message}`);
        }
    }
}

// アプリケーション起動
document.addEventListener('DOMContentLoaded', () => {
    new App();
});
```

---

## 8. テスト計画

### 8.1 ユニットテスト

```python
# tests/test_scraper.py

import pytest
from app.core.scraper import HotPepperScraper

@pytest.mark.asyncio
async def test_scrape_titles_success():
    """正常系: タイトル取得成功"""
    scraper = HotPepperScraper()
    titles = await scraper.scrape_titles("小顔", "ladies")

    assert len(titles) > 0
    assert all(isinstance(t, str) for t in titles)
    assert all(len(t) > 0 for t in titles)

@pytest.mark.asyncio
async def test_scrape_titles_no_results():
    """異常系: 該当なし"""
    scraper = HotPepperScraper()
    titles = await scraper.scrape_titles("存在しないキーワード12345", "ladies")

    assert isinstance(titles, list)
```

### 8.2 統合テスト

```python
# tests/test_api.py

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_generate_templates():
    """テンプレート生成APIテスト"""
    response = client.post("/api/generate", json={
        "keyword": "小顔",
        "gender": "ladies",
        "season": "spring",
        "count": 5
    })

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert len(data["data"]["templates"]) == 5

    # テンプレート構造の検証
    template = data["data"]["templates"][0]
    assert "title" in template
    assert "menu" in template
    assert "comment" in template
    assert "hashtag" in template
```

---

## 9. デプロイ計画

### 9.1 Render設定

```yaml
# render.yaml

services:
  - type: web
    name: style-title-generator
    env: python
    region: singapore
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app.main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: GEMINI_API_KEY
        sync: false
      - key: SECRET_KEY
        generateValue: true
      - key: MAX_SCRAPING_PAGES
        value: 5
      - key: SCRAPING_DELAY
        value: 1.0
      - key: ADMIN_USERNAME
        value: admin
      - key: ADMIN_PASSWORD
        sync: false
```

### 9.2 デプロイ手順

1. **GitHubリポジトリ作成**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <repository-url>
   git push -u origin main
   ```

2. **Renderアカウント設定**
   - Renderにログイン
   - New Web Serviceを選択
   - GitHubリポジトリを接続

3. **環境変数設定**
   - `GEMINI_API_KEY`: Google AI Studioから取得
   - `ADMIN_PASSWORD`: 管理画面用パスワード

4. **デプロイ実行**
   - Renderが自動的にビルドとデプロイを実行

5. **動作確認**
   - エンドポイントにアクセス
   - Swagger UI確認: `https://<app-url>/docs`

---

## 10. リスクと対策

### 10.1 技術的リスク

| リスク | 影響度 | 対策 |
|--------|--------|------|
| HotPepper BeautyのHTML構造変更 | 高 | セレクタを外部設定化、定期的な監視 |
| Gemini APIレート制限 | 中 | リトライロジック実装、バックオフ戦略 |
| スクレイピングブロック | 高 | User-Agent設定、レート制限遵守 |
| JSONパースエラー | 中 | 厳格なバリデーション、エラーハンドリング |

### 10.2 運用リスク

| リスク | 影響度 | 対策 |
|--------|--------|------|
| APIキー漏洩 | 高 | 環境変数管理、.gitignore設定 |
| 大量リクエスト | 中 | レート制限実装 |
| データ損失 | 中 | 自動バックアップ、Git管理 |

---

## 11. 今後の拡張計画

### Phase 2（今後3ヶ月）
- [ ] お気に入り機能
- [ ] テンプレート評価機能
- [ ] ユーザー認証

### Phase 3（今後6ヶ月）
- [ ] 生成履歴のDB保存
- [ ] A/Bテスト機能
- [ ] 分析ダッシュボード

---

## 付録

### A. 開発環境
- Python: 3.10以上
- Node.js: 不要（Vanilla JS使用）
- エディタ: VSCode推奨

### B. 参考資料
- [FastAPI公式ドキュメント](https://fastapi.tiangolo.com/)
- [Google Gen AI Python SDK](https://github.com/googleapis/python-genai)
- [BeautifulSoup4ドキュメント](https://www.crummy.com/software/BeautifulSoup/)

### C. 変更履歴

| バージョン | 日付 | 変更内容 |
|-----------|------|---------|
| 1.0 | 2025-11-15 | 初版作成 |

---

**承認**
- 作成者: Claude Code
- 承認者: -
- 承認日: -
