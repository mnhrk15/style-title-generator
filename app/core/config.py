"""
アプリケーション設定管理
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """アプリケーション設定"""

    # API Keys
    GEMINI_API_KEY: str

    # Security
    SECRET_KEY: str
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str

    # Scraping Settings
    MAX_SCRAPING_PAGES: int = 5
    SCRAPING_DELAY: float = 1.0
    REQUEST_TIMEOUT: int = 10

    # Application Settings
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # HotPepper Beauty URLs
    HOTPEPPER_BASE_URL: str = "https://beauty.hotpepper.jp/CSP/bt/hairCatalogSearch"

    # CSS Selectors for Scraping
    HOTPEPPER_TITLE_SELECTOR: str = "#jsiHoverAlphaLayerScope > li > div.mT5 > a > p > span"
    HOTPEPPER_NEXT_PAGE_SELECTOR: str = "#searchList > div:nth-child(2) > div.pT5.pr.cFix > div > ul > li.pa.top0.right0.afterPage > a"

    # User Agent for Scraping
    USER_AGENT: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

    # Data Paths
    DATA_DIR: str = "data"
    FEATURES_FILE: str = "data/features.json"
    BACKUPS_DIR: str = "data/backups"

    # Gemini Model Settings
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_TEMPERATURE: float = 1.0
    GEMINI_TOP_P: float = 0.95
    GEMINI_TOP_K: int = 40
    GEMINI_MAX_OUTPUT_TOKENS: int = 32768  # 20件のテンプレート生成に十分な容量
    GEMINI_THINKING_BUDGET: int = 0  # 高速化設定

    model_config = {
        "env_file": ".env",
        "case_sensitive": True,
        "extra": "ignore"
    }


# グローバル設定インスタンス
settings = Settings()


# 季節キーワードマッピング
SEASON_KEYWORDS = {
    "spring": {
        "name": "春",
        "keywords": ["春カラー", "桜カラー", "ピンク系", "フェミニン"]
    },
    "rainy": {
        "name": "梅雨",
        "keywords": ["まとまり", "湿気対策", "スタイリング簡単"]
    },
    "summer": {
        "name": "夏",
        "keywords": ["夏カラー", "爽やか", "涼しげ", "透明感"]
    },
    "autumn": {
        "name": "秋",
        "keywords": ["秋カラー", "落ち着き", "大人っぽい", "ブラウン系"]
    },
    "winter": {
        "name": "冬",
        "keywords": ["冬カラー", "艶感", "上品", "ダーク系"]
    },
    "yearend": {
        "name": "年末年始",
        "keywords": ["パーティー", "華やか", "特別感", "イメチェン"]
    }
}

# PVキーワード（ページビュー向上用）
# 生成テンプレートのタイトルに比例配分で含める
# 基準: count=20 のとき各キーワード2件ずつ（合計10件/20件 = 50%）
PV_KEYWORDS: list[str] = [
    "ブリーチなしカラー",
    "春カラー",
    "夏カラー",
    "秋カラー",
    "冬カラー",
]
