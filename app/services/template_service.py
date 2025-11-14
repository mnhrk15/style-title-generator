"""
テンプレート生成サービス
"""

from typing import List, Dict, Any, Optional
import logging

from app.core.scraper import HotPepperScraper
from app.core.gemini import GeminiClient
from app.services.prompt_builder import PromptBuilder
from app.services.feature_service import FeatureKeywordService
from app.utils.exceptions import ScrapingError, GeminiAPIError

logger = logging.getLogger(__name__)


class TemplateService:
    """テンプレート生成サービス"""

    def __init__(self):
        """初期化"""
        self.scraper = HotPepperScraper()
        self.gemini_client = GeminiClient()
        self.prompt_builder = PromptBuilder()
        self.feature_service = FeatureKeywordService()

    async def generate(
        self,
        keyword: str,
        gender: str,
        count: int = 20,
        season: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        テンプレートを生成

        Args:
            keyword: キーワード
            gender: 性別（ladies/mens）
            count: 生成数
            season: 季節（オプション）

        Returns:
            生成されたテンプレートのリスト

        Raises:
            ScrapingError: スクレイピング失敗時
            GeminiAPIError: AI生成失敗時
        """
        logger.info(
            f"Starting template generation: keyword='{keyword}', "
            f"gender={gender}, count={count}, season={season}"
        )

        # 1. 特集キーワードの検索
        feature = self.feature_service.find_by_keyword(keyword, gender)
        if feature:
            logger.info(f"Using feature keyword: {feature.name}")

        # 2. スクレイピング
        logger.info("Step 1/3: Scraping HotPepper Beauty...")
        scraped_titles = await self._scrape_titles(keyword, gender)

        # 3. プロンプト構築
        logger.info("Step 2/3: Building prompt...")
        prompt = self.prompt_builder.build_prompt(
            keyword=keyword,
            gender=gender,
            scraped_titles=scraped_titles,
            count=count,
            season=season,
            feature=feature
        )

        # 4. AI生成
        logger.info("Step 3/3: Generating templates with AI...")
        templates = await self.gemini_client.generate_templates(
            prompt=prompt,
            count=count
        )

        logger.info(f"Template generation completed: {len(templates)} templates")
        return templates

    async def _scrape_titles(
        self,
        keyword: str,
        gender: str
    ) -> List[str]:
        """
        タイトルをスクレイピング

        Args:
            keyword: キーワード
            gender: 性別

        Returns:
            スクレイピングしたタイトルのリスト
        """
        try:
            # リトライ機能付きでスクレイピング
            titles = await self.scraper.scrape_with_retry(
                keyword=keyword,
                gender=gender,
                max_retries=3
            )

            logger.info(f"Scraped {len(titles)} titles")
            return titles

        except ScrapingError as e:
            # スクレイピング失敗時は警告のみで継続
            logger.warning(
                f"Scraping failed but continuing: {e.message}"
            )
            return []

        except Exception as e:
            # 予期しないエラーも警告のみで継続
            logger.warning(
                f"Unexpected scraping error but continuing: {e}"
            )
            return []
