"""
特集キーワードモデル定義
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class FeatureKeyword(BaseModel):
    """特集キーワード"""

    id: str = Field(..., description="一意識別子")
    name: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="特集名（UI表示用）"
    )
    keyword: str = Field(
        ...,
        min_length=1,
        max_length=30,
        description="検索キーワード"
    )
    gender: str = Field(
        ...,
        pattern="^(ladies|mens|both)$",
        description="性別（ladies/mens/both）"
    )
    condition: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="AIへの掲載条件指示"
    )
    enabled: bool = Field(True, description="有効/無効フラグ")
    created_at: datetime = Field(..., description="作成日時")
    updated_at: datetime = Field(..., description="更新日時")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "ftr_20250115_001",
                    "name": "小顔特集",
                    "keyword": "小顔",
                    "gender": "ladies",
                    "condition": "スタイル名に『小顔』という文言を入れること。小顔効果を強調する表現を使用すること。",
                    "enabled": True,
                    "created_at": "2025-01-15T00:00:00Z",
                    "updated_at": "2025-01-15T00:00:00Z"
                }
            ]
        }
    }


class FeatureKeywordCreate(BaseModel):
    """特集キーワード作成"""

    name: str = Field(..., min_length=1, max_length=50)
    keyword: str = Field(..., min_length=1, max_length=30)
    gender: str = Field(..., pattern="^(ladies|mens|both)$")
    condition: str = Field(..., min_length=1, max_length=500)
    enabled: bool = Field(True)


class FeatureKeywordUpdate(BaseModel):
    """特集キーワード更新"""

    name: Optional[str] = Field(None, min_length=1, max_length=50)
    keyword: Optional[str] = Field(None, min_length=1, max_length=30)
    gender: Optional[str] = Field(None, pattern="^(ladies|mens|both)$")
    condition: Optional[str] = Field(None, min_length=1, max_length=500)
    enabled: Optional[bool] = None


class FeatureKeywordListResponse(BaseModel):
    """特集キーワード一覧レスポンス"""

    status: str = Field("success", description="ステータス")
    data: dict = Field(..., description="データ")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "status": "success",
                    "data": {
                        "features": [],
                        "count": 0
                    }
                }
            ]
        }
    }
