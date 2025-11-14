"""
API エンドポイントのテスト
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    """ヘルスチェックエンドポイントのテスト"""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_get_features():
    """特集キーワード一覧取得のテスト"""
    response = client.get("/admin/features")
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
