"""
テンプレート生成APIエンドポイント
"""

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
import time
import logging

from app.models.request import GenerateRequest
from app.models.response import GenerateResponse, GenerateResponseData, ErrorResponse
from app.services.template_service import TemplateService
from app.utils.exceptions import GeminiAPIError, ScrapingError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["generate"])


@router.post(
    "/generate",
    response_model=GenerateResponse,
    summary="AIテンプレート生成",
    description="指定されたキーワード、性別、季節に基づいてAIテンプレートを生成します"
)
async def generate_templates(request: GenerateRequest):
    """
    AIテンプレート生成エンドポイント

    - **keyword**: 検索キーワード（必須）
    - **gender**: 性別（ladies/mens、必須）
    - **season**: 季節（オプション）
    - **count**: 生成数（1-50、デフォルト: 20）
    """
    start_time = time.time()

    logger.info(
        f"Generate request received: keyword='{request.keyword}', "
        f"gender={request.gender}, season={request.season}, count={request.count}"
    )

    try:
        # テンプレート生成サービスの初期化
        service = TemplateService()

        # テンプレート生成
        templates = await service.generate(
            keyword=request.keyword,
            gender=request.gender,
            season=request.season,
            count=request.count
        )

        # 生成時間の計算
        generation_time = time.time() - start_time

        logger.info(
            f"Generate request completed: {len(templates)} templates "
            f"in {generation_time:.2f}s"
        )

        # レスポンス作成
        return GenerateResponse(
            status="success",
            data=GenerateResponseData(
                templates=templates,
                count=len(templates),
                scraped_titles_count=0,  # TODO: 実際の値に更新
                generation_time=generation_time
            )
        )

    except GeminiAPIError as e:
        logger.error(f"Gemini API error: {e.message}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "error",
                "error": {
                    "code": "GEMINI_API_ERROR",
                    "message": e.message,
                    "details": e.details
                }
            }
        )

    except ScrapingError as e:
        logger.error(f"Scraping error: {e.message}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "error",
                "error": {
                    "code": "SCRAPING_ERROR",
                    "message": e.message,
                    "details": e.details
                }
            }
        )

    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "error",
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "予期しないエラーが発生しました",
                    "details": str(e)
                }
            }
        )


@router.get(
    "/health",
    summary="ヘルスチェック",
    description="APIの稼働状況を確認します"
)
async def health_check():
    """
    ヘルスチェックエンドポイント
    """
    return {
        "status": "healthy",
        "version": "1.0.0",
        "service": "ヘアスタイルタイトルジェネレーター"
    }
