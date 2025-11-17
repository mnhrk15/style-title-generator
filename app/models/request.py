"""
リクエストモデル定義
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional


class GenerateRequest(BaseModel):
    """テンプレート生成リクエスト"""

    keyword: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="検索キーワード"
    )
    gender: str = Field(
        ...,
        pattern="^(ladies|mens)$",
        description="性別（ladies/mens）"
    )
    season: Optional[str] = Field(
        None,
        pattern="^(spring|rainy|summer|autumn|winter|yearend)$",
        description="季節（spring/rainy/summer/autumn/winter/yearend）"
    )
    count: int = Field(
        20,
        ge=1,
        le=20,
        description="生成数（1-20）"
    )

    @field_validator('keyword')
    @classmethod
    def keyword_not_empty(cls, v: str) -> str:
        """キーワードの空白チェック"""
        if not v.strip():
            raise ValueError('Keyword cannot be empty')
        return v.strip()

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "keyword": "小顔",
                    "gender": "ladies",
                    "season": "spring",
                    "count": 20
                }
            ]
        }
    }
