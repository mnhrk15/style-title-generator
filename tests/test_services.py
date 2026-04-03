"""
サービスクラスのテスト
"""

import pytest
from app.services.feature_service import FeatureKeywordService
from app.services.prompt_builder import PromptBuilder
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


# --- PVキーワード配分テスト ---


class TestPvDistribution:
    """PVキーワード配分計算のテスト"""

    def setup_method(self):
        self.builder = PromptBuilder()
        self.keywords = ["ブリーチなしカラー", "春カラー", "夏カラー", "秋カラー", "冬カラー"]

    def test_count_20_each_gets_2(self):
        """count=20: 各キーワード2件ずつ、合計10件"""
        dist = self.builder._calculate_pv_distribution(20, self.keywords)
        assert len(dist) == 5
        assert all(c == 2 for _, c in dist)
        assert sum(c for _, c in dist) == 10

    def test_count_10_each_gets_1(self):
        """count=10: 各キーワード1件ずつ、合計5件"""
        dist = self.builder._calculate_pv_distribution(10, self.keywords)
        assert len(dist) == 5
        assert all(c == 1 for _, c in dist)
        assert sum(c for _, c in dist) == 5

    def test_count_5_proportional(self):
        """count=5: 合計2件、2キーワードのみ割り当て"""
        dist = self.builder._calculate_pv_distribution(5, self.keywords)
        assert sum(c for _, c in dist) == 2
        assert len(dist) == 2

    def test_count_3_proportional(self):
        """count=3: 合計1件、1キーワードのみ割り当て"""
        dist = self.builder._calculate_pv_distribution(3, self.keywords)
        assert sum(c for _, c in dist) == 1
        assert len(dist) == 1

    def test_count_1_no_pv(self):
        """count=1: PVキーワードなし"""
        dist = self.builder._calculate_pv_distribution(1, self.keywords)
        assert dist == []

    def test_count_0_no_pv(self):
        """count=0: PVキーワードなし"""
        dist = self.builder._calculate_pv_distribution(0, self.keywords)
        assert dist == []

    def test_count_2_one_keyword(self):
        """count=2: 合計1件、1キーワードのみ"""
        dist = self.builder._calculate_pv_distribution(2, self.keywords)
        assert len(dist) == 1
        assert sum(c for _, c in dist) == 1

    def test_empty_pv_keywords_list(self):
        """空のPVキーワードリストでエラーにならない"""
        dist = self.builder._calculate_pv_distribution(20, [])
        assert dist == []

    def test_remainder_goes_to_first_keywords(self):
        """余りが先頭のキーワードから順に配分される"""
        # count=19: total_pv=9, 9//5=1, 余り4 → 先頭4つが2件、最後1つが1件
        dist = self.builder._calculate_pv_distribution(19, self.keywords)
        assert dist[0] == ("ブリーチなしカラー", 2)
        assert dist[1] == ("春カラー", 2)
        assert dist[2] == ("夏カラー", 2)
        assert dist[3] == ("秋カラー", 2)
        assert dist[4] == ("冬カラー", 1)

    def test_total_never_exceeds_count(self):
        """配分合計がcountを超えないことを確認"""
        for count in range(1, 21):
            dist = self.builder._calculate_pv_distribution(count, self.keywords)
            total = sum(c for _, c in dist)
            assert total <= count


class TestPvPromptSection:
    """PVキーワードプロンプトセクションのテスト"""

    def setup_method(self):
        self.builder = PromptBuilder()

    def test_pv_section_included_in_prompt(self):
        """count=10: PVセクションがプロンプトに含まれる"""
        prompt = self.builder.build_prompt("小顔", "ladies", [], count=10)
        assert "PVキーワード指定" in prompt
        assert "ブリーチなしカラー" in prompt
        assert "春カラー" in prompt

    def test_pv_section_excluded_when_count_1(self):
        """count=1: PVセクションがプロンプトに含まれない"""
        prompt = self.builder.build_prompt("小顔", "ladies", [], count=1)
        assert "PVキーワード指定" not in prompt

    def test_pv_section_coexists_with_user_keyword(self):
        """PVセクションにユーザーキーワードが含まれる"""
        prompt = self.builder.build_prompt("韓国風", "ladies", [], count=10)
        assert "韓国風" in prompt
        assert "ブリーチなしカラー" in prompt

    def test_pv_section_empty_string_for_count_1(self):
        """count=1: _build_pv_keywords_sectionが空文字列を返す"""
        section = self.builder._build_pv_keywords_section("小顔", 1)
        assert section == ""

    def test_pv_section_with_season(self):
        """季節指定とPVキーワードが共存する"""
        prompt = self.builder.build_prompt("小顔", "ladies", [], count=10, season="spring")
        assert "PVキーワード指定" in prompt
        assert "季節指定" in prompt

    def test_no_triple_newlines_without_pv(self):
        """PVセクション省略時に三重改行が入らない"""
        prompt = self.builder.build_prompt("小顔", "ladies", [], count=1)
        assert "\n\n\n" not in prompt

    def test_all_sections_present_with_pv(self):
        """PVセクション含め全セクションが存在する"""
        prompt = self.builder.build_prompt("小顔", "ladies", ["参考タイトル"], count=10)
        for section in ["あなたの役割", "タスク", "PVキーワード指定",
                        "参考データ", "生成ガイドライン", "出力形式"]:
            assert section in prompt, f"セクション '{section}' が見つからない"
