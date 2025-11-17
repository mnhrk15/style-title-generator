"""
FastAPIメインアプリケーション
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import logging
import os

from app.api import generate, admin
from app.core.config import settings
from app.core.auth import verify_credentials
from app.utils.logger import setup_logger

# ロガーのセットアップ
logger = setup_logger(__name__, level=settings.LOG_LEVEL)

# FastAPIアプリケーションの作成
app = FastAPI(
    title="ヘアスタイルタイトルジェネレーター API",
    description="HotPepper Beauty連動AIテンプレート生成システム",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORSミドルウェアの設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 本番環境では適切に制限すること
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# APIルーターの登録
app.include_router(generate.router)
app.include_router(admin.router)

# 静的ファイルの配信
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/", include_in_schema=False)
async def root():
    """
    ルートエンドポイント - index.htmlを返す
    """
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {
        "message": "ヘアスタイルタイトルジェネレーター API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/admin", include_in_schema=False)
async def admin_page(username: str = Depends(verify_credentials)):
    """
    管理画面エンドポイント - admin.htmlを返す（認証必須）
    """
    admin_path = os.path.join(static_dir, "admin.html")
    if os.path.exists(admin_path):
        return FileResponse(admin_path)
    return {
        "message": "管理画面が見つかりません",
        "error": "admin.html not found"
    }


@app.on_event("startup")
async def startup_event():
    """
    アプリケーション起動時の処理
    """
    logger.info("=" * 60)
    logger.info("ヘアスタイルタイトルジェネレーター API 起動")
    logger.info(f"Version: 1.0.0")
    logger.info(f"Debug Mode: {settings.DEBUG}")
    logger.info(f"Log Level: {settings.LOG_LEVEL}")
    logger.info("=" * 60)

    # データディレクトリの確認
    os.makedirs(settings.DATA_DIR, exist_ok=True)
    os.makedirs(settings.BACKUPS_DIR, exist_ok=True)
    logger.info(f"Data directory: {settings.DATA_DIR}")
    logger.info(f"Backups directory: {settings.BACKUPS_DIR}")

    # 特集キーワードファイルの確認
    if os.path.exists(settings.FEATURES_FILE):
        logger.info(f"Features file found: {settings.FEATURES_FILE}")
    else:
        logger.warning(f"Features file not found: {settings.FEATURES_FILE}")
        logger.info("Features file will be created on first access")


@app.on_event("shutdown")
async def shutdown_event():
    """
    アプリケーション終了時の処理
    """
    logger.info("=" * 60)
    logger.info("ヘアスタイルタイトルジェネレーター API 終了")
    logger.info("=" * 60)


# 開発用サーバー起動（直接実行時）
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
