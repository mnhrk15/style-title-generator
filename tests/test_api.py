"""
API エンドポイントのテスト
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings

client = TestClient(app)


def test_health_check():
    """ヘルスチェックエンドポイントのテスト"""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_get_features_without_auth():
    """特集キーワード一覧取得のテスト（認証なし）"""
    response = client.get("/admin/features")
    assert response.status_code == 401
    data = response.json()
    assert data["detail"] == "Not authenticated"


def test_get_features_with_wrong_auth():
    """特集キーワード一覧取得のテスト（誤った認証情報）"""
    response = client.get(
        "/admin/features",
        auth=("wrong_user", "wrong_password")
    )
    assert response.status_code == 401
    data = response.json()
    assert data["detail"] == "Incorrect username or password"


def test_get_features_with_auth():
    """特集キーワード一覧取得のテスト（正しい認証情報）"""
    response = client.get(
        "/admin/features",
        auth=(settings.ADMIN_USERNAME, settings.ADMIN_PASSWORD)
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "features" in data["data"]
    assert "count" in data["data"]


def test_generate_templates_missing_keyword():
    """キーワード未指定でのテンプレート生成テスト（バリデーションエラー）"""
    response = client.post("/api/generate", json={
        "keyword": "",
        "gender": "ladies",
        "count": 5
    })
    assert response.status_code == 422  # バリデーションエラー


def test_generate_templates_invalid_gender():
    """不正な性別でのテンプレート生成テスト"""
    response = client.post("/api/generate", json={
        "keyword": "test",
        "gender": "invalid",
        "count": 5
    })
    assert response.status_code == 422  # バリデーションエラー


def test_root_endpoint():
    """ルートエンドポイントのテスト"""
    response = client.get("/")
    assert response.status_code == 200
