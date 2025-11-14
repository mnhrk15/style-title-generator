"""
ロギング設定
"""

import logging
import sys
from typing import Optional


def setup_logger(
    name: str,
    level: str = "INFO",
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    ロガーのセットアップ

    Args:
        name: ロガー名
        level: ログレベル
        format_string: フォーマット文字列

    Returns:
        設定済みロガー
    """
    if format_string is None:
        format_string = (
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

    # ロガーの作成
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    # ハンドラーが既に設定されている場合はスキップ
    if logger.handlers:
        return logger

    # コンソールハンドラーの作成
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper()))

    # フォーマッターの設定
    formatter = logging.Formatter(format_string)
    console_handler.setFormatter(formatter)

    # ハンドラーの追加
    logger.addHandler(console_handler)

    return logger
