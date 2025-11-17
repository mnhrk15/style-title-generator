"""
認証機能
"""

import secrets
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.core.config import settings

# HTTP Basic認証のセキュリティスキーム
security = HTTPBasic()


def verify_credentials(
    credentials: HTTPBasicCredentials = Depends(security)
) -> str:
    """
    HTTP Basic認証の検証

    Args:
        credentials: HTTP Basic認証の認証情報

    Returns:
        str: 認証されたユーザー名

    Raises:
        HTTPException: 認証失敗時
    """
    # ユーザー名の検証（タイミング攻撃対策）
    correct_username = secrets.compare_digest(
        credentials.username.encode("utf-8"),
        settings.ADMIN_USERNAME.encode("utf-8")
    )

    # パスワードの検証（タイミング攻撃対策）
    correct_password = secrets.compare_digest(
        credentials.password.encode("utf-8"),
        settings.ADMIN_PASSWORD.encode("utf-8")
    )

    # 認証失敗時
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )

    return credentials.username
