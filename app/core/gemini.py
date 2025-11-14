"""
Google Gemini API 統合
"""

from google import genai
from google.genai import types
from typing import List, Dict, Any
import json
import logging

from app.core.config import settings
from app.utils.exceptions import GeminiAPIError
from app.utils.validators import validate_templates

logger = logging.getLogger(__name__)


class GeminiClient:
    """Gemini API クライアント"""

    def __init__(self):
        """初期化"""
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model = settings.GEMINI_MODEL

    async def generate_templates(
        self,
        prompt: str,
        count: int = 20
    ) -> List[Dict[str, Any]]:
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
            logger.info(f"Generating {count} templates using Gemini API")
            logger.debug(f"Prompt length: {len(prompt)} characters")

            # Gemini API呼び出し
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=settings.GEMINI_TEMPERATURE,
                    top_p=settings.GEMINI_TOP_P,
                    top_k=settings.GEMINI_TOP_K,
                    max_output_tokens=settings.GEMINI_MAX_OUTPUT_TOKENS,
                    response_mime_type='application/json'
                )
            )

            # レスポンスのテキスト取得
            response_text = response.text
            logger.debug(f"Response length: {len(response_text)} characters")

            # JSONパース
            try:
                templates = json.loads(response_text)
            except json.JSONDecodeError as e:
                logger.error(f"JSON parse error: {e}")
                logger.error(f"Response text: {response_text[:500]}")
                raise GeminiAPIError(
                    "Failed to parse JSON response",
                    f"JSONDecodeError: {e}"
                )

            # 型チェック
            if not isinstance(templates, list):
                logger.error(f"Response is not a list: {type(templates)}")
                raise GeminiAPIError(
                    "Response is not a list",
                    f"Expected list, got {type(templates)}"
                )

            # バリデーション
            try:
                validate_templates(templates)
            except Exception as e:
                logger.warning(f"Template validation warning: {e}")
                # 警告のみで継続

            # 指定数まで切り出し
            templates = templates[:count]

            logger.info(
                f"Successfully generated {len(templates)} templates "
                f"(requested: {count})"
            )

            return templates

        except GeminiAPIError:
            # 既にGeminiAPIErrorの場合は再スロー
            raise

        except Exception as e:
            logger.error(f"Unexpected error in Gemini API call: {e}")
            raise GeminiAPIError(
                "AI生成に失敗しました",
                str(e)
            )

    def test_connection(self) -> bool:
        """
        API接続テスト

        Returns:
            接続成功の可否
        """
        try:
            logger.info("Testing Gemini API connection...")

            response = self.client.models.generate_content(
                model=self.model,
                contents="Hello, this is a test."
            )

            if response and response.text:
                logger.info("Gemini API connection successful")
                return True
            else:
                logger.error("Gemini API connection failed: No response")
                return False

        except Exception as e:
            logger.error(f"Gemini API connection test failed: {e}")
            return False
