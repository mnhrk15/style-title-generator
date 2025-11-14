"""
HotPepper Beauty スクレイピング機能
"""

import aiohttp
import asyncio
import ssl
from bs4 import BeautifulSoup
from typing import List
from urllib.parse import quote
import logging

from app.core.config import settings
from app.utils.exceptions import ScrapingError

logger = logging.getLogger(__name__)


class HotPepperScraper:
    """HotPepper Beauty スクレイパー"""

    def __init__(self):
        """初期化"""
        self.base_url = settings.HOTPEPPER_BASE_URL
        self.max_pages = settings.MAX_SCRAPING_PAGES
        self.delay = settings.SCRAPING_DELAY
        self.timeout = settings.REQUEST_TIMEOUT
        self.title_selector = settings.HOTPEPPER_TITLE_SELECTOR
        self.next_page_selector = settings.HOTPEPPER_NEXT_PAGE_SELECTOR
        self.user_agent = settings.USER_AGENT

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

        Raises:
            ScrapingError: スクレイピング失敗時
        """
        gender_path = "ladys" if gender == "ladies" else "mens"
        titles = []

        headers = {
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'ja,en-US;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        }

        # SSL証明書検証を無効化（必要に応じて）
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        try:
            connector = aiohttp.TCPConnector(ssl=ssl_context)
            async with aiohttp.ClientSession(headers=headers, connector=connector) as session:
                for page in range(1, self.max_pages + 1):
                    url = f"{self.base_url}/{gender_path}/condtion/"
                    params = {'keyword': keyword, 'pn': page}

                    try:
                        logger.info(f"Scraping page {page} for keyword '{keyword}' ({gender})")

                        async with session.get(
                            url,
                            params=params,
                            timeout=aiohttp.ClientTimeout(total=self.timeout)
                        ) as response:

                            if response.status != 200:
                                logger.warning(
                                    f"HTTP {response.status} on page {page}. "
                                    f"URL: {response.url}"
                                )
                                if response.status >= 400:
                                    break
                                continue

                            html = await response.text()
                            soup = BeautifulSoup(html, 'lxml')

                            # タイトル抽出
                            title_elements = soup.select(self.title_selector)
                            page_titles = [
                                el.get_text(strip=True)
                                for el in title_elements
                                if el.get_text(strip=True)
                            ]

                            titles.extend(page_titles)
                            logger.info(
                                f"Page {page}: Found {len(page_titles)} titles "
                                f"(Total: {len(titles)})"
                            )

                            # タイトルが見つからない場合は終了
                            if len(page_titles) == 0:
                                logger.info("No titles found on this page, stopping")
                                break

                            # 次ページボタンの確認
                            next_button = soup.select_one(self.next_page_selector)
                            if not next_button:
                                logger.info("No more pages available")
                                break

                            # レート制限対策（最終ページ以外）
                            if page < self.max_pages:
                                await asyncio.sleep(self.delay)

                    except asyncio.TimeoutError:
                        logger.warning(f"Timeout on page {page}")
                        break
                    except aiohttp.ClientError as e:
                        logger.error(f"Client error on page {page}: {e}")
                        break
                    except Exception as e:
                        logger.error(f"Error scraping page {page}: {e}")
                        # ページ単位のエラーは継続
                        continue

        except Exception as e:
            logger.error(f"Fatal error in scraping: {e}")
            raise ScrapingError(
                "スクレイピングに失敗しました",
                str(e)
            )

        logger.info(f"Scraping completed: Total {len(titles)} titles collected")

        if len(titles) == 0:
            logger.warning(
                f"No titles found for keyword '{keyword}' ({gender}). "
                "This might indicate a problem with the scraping logic or "
                "the keyword has no results."
            )

        return titles

    async def scrape_with_retry(
        self,
        keyword: str,
        gender: str,
        max_retries: int = 3
    ) -> List[str]:
        """
        リトライ機能付きスクレイピング

        Args:
            keyword: 検索キーワード
            gender: 性別
            max_retries: 最大リトライ回数

        Returns:
            タイトルのリスト

        Raises:
            ScrapingError: 最大リトライ回数を超えた場合
        """
        retry_delay = 2  # 秒

        for attempt in range(max_retries):
            try:
                titles = await self.scrape_titles(keyword, gender)
                return titles

            except ScrapingError as e:
                if attempt < max_retries - 1:
                    logger.warning(
                        f"Scraping attempt {attempt + 1} failed. "
                        f"Retrying in {retry_delay} seconds..."
                    )
                    await asyncio.sleep(retry_delay)
                else:
                    logger.error(f"All {max_retries} scraping attempts failed")
                    raise

        return []
