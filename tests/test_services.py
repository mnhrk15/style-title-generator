"""
サービスクラスのテスト
"""

import pytest
from app.services.feature_service import FeatureKeywordService
from app.models.feature import FeatureKeywordCreate


def test_feature_service_initialization():
    """特集キーワードサービスの初期化テスト"""
    service = FeatureKeywordService()
    assert service is not None
    assert service.features_file is not None


def test_get_all_features():
    """全特集キーワード取得のテスト"""
    service = FeatureKeywordService()
    features = service.get_all()
    assert isinstance(features, list)


def test_find_by_keyword():
    """キーワード検索のテスト"""
    service = FeatureKeywordService()

    # 存在するキーワードで検索
    feature = service.find_by_keyword("小顔", "ladies")
    if feature:
        assert feature.keyword in "小顔"
        assert feature.enabled is True

    # 存在しないキーワードで検索
    feature = service.find_by_keyword("存在しないキーワード12345", "ladies")
    assert feature is None
