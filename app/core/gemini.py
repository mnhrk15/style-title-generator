"""
Google Gemini API 統合
"""

from google import genai
from google.genai import types
from typing import List, Dict, Any, Optional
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
            logger.debug(f"Model: {self.model}")
            logger.debug(f"Max output tokens: {settings.GEMINI_MAX_OUTPUT_TOKENS}")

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

            logger.debug(f"Response received. Candidates: {len(response.candidates) if hasattr(response, 'candidates') else 'N/A'}")
            if hasattr(response, 'candidates') and response.candidates:
                logger.debug(f"Finish reason: {response.candidates[0].finish_reason if hasattr(response.candidates[0], 'finish_reason') else 'N/A'}")

            # レスポンスのテキスト取得
            response_text = response.text
            logger.debug(f"Response length: {len(response_text)} characters")
            logger.debug(f"First 200 chars: {response_text[:200]}")
            logger.debug(f"Last 200 chars: {response_text[-200:]}")

            # JSONパース
            try:
                templates = json.loads(response_text)
            except json.JSONDecodeError as e:
                logger.error(f"JSON parse error: {e}")
                logger.error(f"Response text (full): {response_text}")
                logger.error(f"Response length: {len(response_text)}")
                logger.error(f"Char at error position {e.pos if hasattr(e, 'pos') else 'N/A'}: {response_text[e.pos-10:e.pos+10] if hasattr(e, 'pos') and e.pos else 'N/A'}")

                # 不完全なJSONの修復を試みる
                logger.warning("Attempting to repair incomplete JSON response...")
                repaired_text = self._attempt_json_repair(response_text)

                if repaired_text:
                    try:
                        templates = json.loads(repaired_text)
                        logger.info(f"Successfully repaired JSON. Recovered {len(templates)} templates.")
                    except json.JSONDecodeError as repair_error:
                        logger.error(f"Failed to repair JSON: {repair_error}")
                        raise GeminiAPIError(
                            "Failed to parse JSON response even after repair attempt",
                            f"JSONDecodeError at position {e.pos if hasattr(e, 'pos') else 'unknown'}: {e}"
                        )
                else:
                    raise GeminiAPIError(
                        "Failed to parse JSON response",
                        f"JSONDecodeError at position {e.pos if hasattr(e, 'pos') else 'unknown'}: {e}"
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

    def _attempt_json_repair(self, text: str) -> Optional[str]:
        """
        不完全なJSONレスポンスの修復を試みる

        Args:
            text: 修復を試みるテキスト

        Returns:
            修復されたJSON文字列、または None
        """
        try:
            # 末尾の不完全なオブジェクトを削除して配列を閉じる
            # 最後の完全なオブジェクトを見つける
            last_complete_obj = text.rfind('},')

            if last_complete_obj == -1:
                # カンマ付きのオブジェクトが見つからない場合、最初のオブジェクトだけ保持
                last_complete_obj = text.rfind('}')
                if last_complete_obj == -1:
                    return None
                repaired = text[:last_complete_obj + 1] + '\n]'
            else:
                # 最後の完全なオブジェクトまでを保持して配列を閉じる
                repaired = text[:last_complete_obj + 1] + '\n]'

            logger.debug(f"Attempted repair: Original length={len(text)}, Repaired length={len(repaired)}")
            return repaired

        except Exception as e:
            logger.error(f"Error during JSON repair: {e}")
            return None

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
