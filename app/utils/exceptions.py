"""
カスタム例外定義
"""


class BaseAppException(Exception):
    """アプリケーション基底例外"""

    def __init__(self, message: str, details: str = None):
        self.message = message
        self.details = details
        super().__init__(self.message)


class ScrapingError(BaseAppException):
    """スクレイピングエラー"""
    pass


class GeminiAPIError(BaseAppException):
    """Gemini APIエラー"""
    pass


class FeatureKeywordNotFoundError(BaseAppException):
    """特集キーワードが見つからないエラー"""
    pass


class ValidationError(BaseAppException):
    """バリデーションエラー"""
    pass
