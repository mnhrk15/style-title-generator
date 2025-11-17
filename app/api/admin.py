"""
管理画面APIエンドポイント
"""

from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
import logging

from app.models.feature import (
    FeatureKeyword,
    FeatureKeywordCreate,
    FeatureKeywordUpdate,
    FeatureKeywordListResponse
)
from app.services.feature_service import FeatureKeywordService
from app.utils.exceptions import FeatureKeywordNotFoundError
from app.core.auth import verify_credentials

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get(
    "/features",
    response_model=FeatureKeywordListResponse,
    summary="特集キーワード一覧取得",
    description="全ての特集キーワードを取得します"
)
async def get_features(username: str = Depends(verify_credentials)):
    """
    特集キーワード一覧取得エンドポイント
    """
    try:
        service = FeatureKeywordService()
        features = service.get_all()

        return FeatureKeywordListResponse(
            status="success",
            data={
                "features": [f.model_dump() for f in features],
                "count": len(features)
            }
        )

    except Exception as e:
        logger.error(f"Error getting features: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get(
    "/features/{feature_id}",
    response_model=FeatureKeyword,
    summary="特集キーワード詳細取得",
    description="指定されたIDの特集キーワードを取得します"
)
async def get_feature(feature_id: str, username: str = Depends(verify_credentials)):
    """
    特集キーワード詳細取得エンドポイント
    """
    try:
        service = FeatureKeywordService()
        feature = service.get_by_id(feature_id)

        if not feature:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Feature keyword not found: {feature_id}"
            )

        return feature

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting feature: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post(
    "/features",
    response_model=FeatureKeyword,
    status_code=status.HTTP_201_CREATED,
    summary="特集キーワード新規作成",
    description="新しい特集キーワードを作成します"
)
async def create_feature(
    feature_create: FeatureKeywordCreate,
    username: str = Depends(verify_credentials)
):
    """
    特集キーワード新規作成エンドポイント
    """
    try:
        service = FeatureKeywordService()
        feature = service.create(feature_create)

        logger.info(f"Created feature: {feature.id} - {feature.name}")
        return feature

    except Exception as e:
        logger.error(f"Error creating feature: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.put(
    "/features/{feature_id}",
    response_model=FeatureKeyword,
    summary="特集キーワード更新",
    description="既存の特集キーワードを更新します"
)
async def update_feature(
    feature_id: str,
    feature_update: FeatureKeywordUpdate,
    username: str = Depends(verify_credentials)
):
    """
    特集キーワード更新エンドポイント
    """
    try:
        service = FeatureKeywordService()
        feature = service.update(feature_id, feature_update)

        logger.info(f"Updated feature: {feature_id}")
        return feature

    except FeatureKeywordNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message
        )
    except Exception as e:
        logger.error(f"Error updating feature: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete(
    "/features/{feature_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="特集キーワード削除",
    description="指定されたIDの特集キーワードを削除します"
)
async def delete_feature(feature_id: str, username: str = Depends(verify_credentials)):
    """
    特集キーワード削除エンドポイント
    """
    try:
        service = FeatureKeywordService()
        service.delete(feature_id)

        logger.info(f"Deleted feature: {feature_id}")
        return None

    except FeatureKeywordNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message
        )
    except Exception as e:
        logger.error(f"Error deleting feature: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
