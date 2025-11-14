"""
レスポンスモデル定義
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict


class Template(BaseModel):
    """テンプレート"""

    title: str = Field(..., description="タイトル（27-30文字）")
    menu: str = Field(..., description="メニュー（45-50文字）")
    comment: str = Field(..., description="コメント（90-120文字）")
    hashtag: List[str] = Field(..., description="ハッシュタグ（7-10個）")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "◎小顔×韓国風◎20代30代×くびれヘア×ブリーチなし",
                    "menu": "カット+イルミナカラー+サロントリートメント+前髪カット込み",
                    "comment": "小顔効果抜群の韓国風くびれヘアで、輪郭をカバーしながらトレンド感もバッチリ！",
                    "hashtag": ["小顔ヘア", "韓国風ヘア", "くびれヘア", "ブリーチなし"]
                }
            ]
        }
    }


class GenerateResponseData(BaseModel):
    """生成レスポンスデータ"""

    templates: List[Template] = Field(..., description="生成されたテンプレート")
    count: int = Field(..., description="生成数")
    scraped_titles_count: Optional[int] = Field(0, description="スクレイピングしたタイトル数")
    generation_time: float = Field(..., description="生成時間（秒）")


class GenerateResponse(BaseModel):
    """生成レスポンス"""

    status: str = Field(..., description="ステータス（success/error）")
    data: Optional[GenerateResponseData] = None
    error: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """エラーレスポンス"""

    status: str = Field("error", description="ステータス")
    error: Dict[str, Any] = Field(..., description="エラー情報")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "status": "error",
                    "error": {
                        "code": "SCRAPING_FAILED",
                        "message": "スクレイピングに失敗しました",
                        "details": "タイムアウトが発生しました"
                    }
                }
            ]
        }
    }
