"""
バリデーション関数
"""

from typing import List
from app.utils.exceptions import ValidationError


def validate_template(template: dict) -> bool:
    """
    テンプレートのバリデーション

    Args:
        template: テンプレート辞書

    Returns:
        バリデーション結果

    Raises:
        ValidationError: バリデーション失敗時
    """
    required_keys = ['title', 'menu', 'comment', 'hashtag']

    # 必須キーの確認
    for key in required_keys:
        if key not in template:
            raise ValidationError(
                f"Missing required key: {key}",
                f"Template must contain: {', '.join(required_keys)}"
            )

    # 型の確認
    if not isinstance(template['title'], str):
        raise ValidationError("title must be a string")

    if not isinstance(template['menu'], str):
        raise ValidationError("menu must be a string")

    if not isinstance(template['comment'], str):
        raise ValidationError("comment must be a string")

    if not isinstance(template['hashtag'], list):
        raise ValidationError("hashtag must be a list")

    # 文字数の確認（警告レベル）
    title_len = len(template['title'])
    if not (27 <= title_len <= 30):
        # 警告のみ（厳密には制限しない）
        pass

    menu_len = len(template['menu'])
    if not (45 <= menu_len <= 50):
        # 警告のみ
        pass

    comment_len = len(template['comment'])
    if not (90 <= comment_len <= 120):
        # 警告のみ
        pass

    # ハッシュタグ数の確認
    hashtag_count = len(template['hashtag'])
    if not (7 <= hashtag_count <= 10):
        # 警告のみ
        pass

    return True


def validate_templates(templates: List[dict]) -> bool:
    """
    テンプレートリストのバリデーション

    Args:
        templates: テンプレートリスト

    Returns:
        バリデーション結果

    Raises:
        ValidationError: バリデーション失敗時
    """
    if not isinstance(templates, list):
        raise ValidationError("templates must be a list")

    if len(templates) == 0:
        raise ValidationError("templates cannot be empty")

    for i, template in enumerate(templates):
        try:
            validate_template(template)
        except ValidationError as e:
            raise ValidationError(
                f"Template {i} validation failed: {e.message}",
                e.details
            )

    return True
