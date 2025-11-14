"""
特集キーワード管理サービス
"""

import json
import os
from typing import List, Optional
from datetime import datetime
import shutil
import logging

from app.models.feature import (
    FeatureKeyword,
    FeatureKeywordCreate,
    FeatureKeywordUpdate
)
from app.core.config import settings
from app.utils.exceptions import FeatureKeywordNotFoundError

logger = logging.getLogger(__name__)


class FeatureKeywordService:
    """特集キーワード管理サービス"""

    def __init__(self):
        """初期化"""
        self.features_file = settings.FEATURES_FILE
        self.backups_dir = settings.BACKUPS_DIR

        # データディレクトリの作成
        os.makedirs(os.path.dirname(self.features_file), exist_ok=True)
        os.makedirs(self.backups_dir, exist_ok=True)

        # データファイルの初期化
        if not os.path.exists(self.features_file):
            self._initialize_features_file()

    def _initialize_features_file(self):
        """特集キーワードファイルの初期化"""
        initial_data = {
            "version": "1.0",
            "last_updated": datetime.now().isoformat(),
            "features": []
        }

        with open(self.features_file, 'w', encoding='utf-8') as f:
            json.dump(initial_data, f, ensure_ascii=False, indent=2)

        logger.info(f"Initialized features file: {self.features_file}")

    def _load_features_data(self) -> dict:
        """特集キーワードデータの読み込み"""
        try:
            with open(self.features_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data
        except Exception as e:
            logger.error(f"Failed to load features data: {e}")
            return {
                "version": "1.0",
                "last_updated": datetime.now().isoformat(),
                "features": []
            }

    def _save_features_data(self, data: dict):
        """特集キーワードデータの保存"""
        # バックアップ作成
        if os.path.exists(self.features_file):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(
                self.backups_dir,
                f"features_{timestamp}.json"
            )
            shutil.copy2(self.features_file, backup_file)
            logger.info(f"Created backup: {backup_file}")

        # データ保存
        data["last_updated"] = datetime.now().isoformat()

        with open(self.features_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        logger.info(f"Saved features data: {self.features_file}")

    def get_all(self) -> List[FeatureKeyword]:
        """
        全ての特集キーワードを取得

        Returns:
            特集キーワードのリスト
        """
        data = self._load_features_data()
        features = [
            FeatureKeyword(**feature)
            for feature in data.get("features", [])
        ]
        logger.info(f"Loaded {len(features)} features")
        return features

    def get_by_id(self, feature_id: str) -> Optional[FeatureKeyword]:
        """
        IDで特集キーワードを取得

        Args:
            feature_id: 特集キーワードID

        Returns:
            特集キーワード（存在しない場合はNone）
        """
        features = self.get_all()
        for feature in features:
            if feature.id == feature_id:
                return feature
        return None

    def find_by_keyword(self, keyword: str, gender: str) -> Optional[FeatureKeyword]:
        """
        キーワードと性別で特集キーワードを検索

        Args:
            keyword: キーワード
            gender: 性別

        Returns:
            マッチした特集キーワード（存在しない場合はNone）
        """
        features = self.get_all()

        for feature in features:
            if not feature.enabled:
                continue

            # 性別のマッチング
            if feature.gender != "both" and feature.gender != gender:
                continue

            # キーワードのマッチング（部分一致）
            if feature.keyword.lower() in keyword.lower():
                logger.info(
                    f"Found matching feature: {feature.name} "
                    f"(keyword: {feature.keyword})"
                )
                return feature

        return None

    def create(self, feature_create: FeatureKeywordCreate) -> FeatureKeyword:
        """
        新規特集キーワードを作成

        Args:
            feature_create: 作成データ

        Returns:
            作成された特集キーワード
        """
        data = self._load_features_data()

        # IDの生成
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        feature_id = f"ftr_{timestamp}_{len(data['features']) + 1:03d}"

        # 新規特集キーワードの作成
        now = datetime.now()
        new_feature = FeatureKeyword(
            id=feature_id,
            name=feature_create.name,
            keyword=feature_create.keyword,
            gender=feature_create.gender,
            condition=feature_create.condition,
            enabled=feature_create.enabled,
            created_at=now,
            updated_at=now
        )

        # データ追加
        data["features"].append(new_feature.model_dump(mode='json'))
        self._save_features_data(data)

        logger.info(f"Created feature: {new_feature.id} - {new_feature.name}")
        return new_feature

    def update(
        self,
        feature_id: str,
        feature_update: FeatureKeywordUpdate
    ) -> FeatureKeyword:
        """
        特集キーワードを更新

        Args:
            feature_id: 特集キーワードID
            feature_update: 更新データ

        Returns:
            更新された特集キーワード

        Raises:
            FeatureKeywordNotFoundError: 特集キーワードが見つからない場合
        """
        data = self._load_features_data()
        features = data["features"]

        # 該当する特集キーワードを検索
        for i, feature_dict in enumerate(features):
            if feature_dict["id"] == feature_id:
                # 更新処理
                update_data = feature_update.model_dump(exclude_unset=True)
                feature_dict.update(update_data)
                feature_dict["updated_at"] = datetime.now().isoformat()

                # 保存
                self._save_features_data(data)

                updated_feature = FeatureKeyword(**feature_dict)
                logger.info(f"Updated feature: {feature_id}")
                return updated_feature

        raise FeatureKeywordNotFoundError(
            f"Feature keyword not found: {feature_id}"
        )

    def delete(self, feature_id: str) -> bool:
        """
        特集キーワードを削除

        Args:
            feature_id: 特集キーワードID

        Returns:
            削除成功の可否

        Raises:
            FeatureKeywordNotFoundError: 特集キーワードが見つからない場合
        """
        data = self._load_features_data()
        features = data["features"]

        # 該当する特集キーワードを検索
        for i, feature_dict in enumerate(features):
            if feature_dict["id"] == feature_id:
                # 削除
                del features[i]
                self._save_features_data(data)

                logger.info(f"Deleted feature: {feature_id}")
                return True

        raise FeatureKeywordNotFoundError(
            f"Feature keyword not found: {feature_id}"
        )
