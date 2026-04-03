"""
プロンプト構築サービス
"""

from typing import List, Optional
import logging

from app.models.feature import FeatureKeyword
from app.core.config import SEASON_KEYWORDS, PV_KEYWORDS

logger = logging.getLogger(__name__)


class PromptBuilder:
    """プロンプト構築サービス"""

    def build_prompt(
        self,
        keyword: str,
        gender: str,
        scraped_titles: List[str],
        count: int = 20,
        season: Optional[str] = None,
        feature: Optional[FeatureKeyword] = None
    ) -> str:
        """
        生成用プロンプトを構築

        Args:
            keyword: キーワード
            gender: 性別
            scraped_titles: スクレイピングしたタイトル
            count: 生成数
            season: 季節（オプション）
            feature: 特集キーワード（オプション）

        Returns:
            構築されたプロンプト
        """
        logger.info(
            f"Building prompt for keyword='{keyword}', gender={gender}, "
            f"season={season}, feature={feature.name if feature else None}"
        )

        # ペルソナ定義
        persona = self._build_persona(gender)

        # タスク定義
        task = self._build_task(keyword, count)

        # 動的指示
        dynamic_instructions = self._build_dynamic_instructions(
            keyword, season, feature
        )

        # 参考データ
        reference_data = self._build_reference_data(scraped_titles)

        # 生成ガイドライン
        guidelines = self._build_guidelines(gender)

        # 出力形式
        output_format = self._build_output_format()

        # PVキーワード指示
        pv_section = self._build_pv_keywords_section(keyword, count)

        # 統合（空セクションを除外）
        sections = [
            persona, task, pv_section, dynamic_instructions,
            reference_data, guidelines, output_format
        ]
        sections = [s for s in sections if s]
        prompt = "\n\n".join(sections) + "\n"

        logger.debug(f"Prompt built: {len(prompt)} characters")
        return prompt

    def _build_persona(self, gender: str) -> str:
        """ペルソナ定義"""
        if gender == "ladies":
            return """# あなたの役割

あなたは日本のレディース美容トレンドに詳しく、魅力的なコピーライティングが得意な
プロのマーケターです。HotPepper Beautyの人気サロンで使われる効果的なキャッチコピーの
特徴を熟知しています。"""
        else:
            return """# あなたの役割

あなたは日本のメンズ美容トレンドに詳しく、魅力的なコピーライティングが得意な
プロのマーケターです。HotPepper Beautyの人気サロンで使われる効果的なキャッチコピーの
特徴を熟知しています。"""

    def _build_task(self, keyword: str, count: int) -> str:
        """タスク定義"""
        return f"""# タスク

ヘアサロンのマーケティング用テンプレートを{count}件生成してください。

## 【最重要ルール】

生成する「タイトル」には、入力されたキーワード「{keyword}」を含め、
合計で「必ず5つ以上」のキーワード（例: ブリーチなし、20代30代、韓国風など）を
盛り込むことが厳格に要求されます。

このルールは絶対に守ってください。"""

    def _build_dynamic_instructions(
        self,
        keyword: str,
        season: Optional[str],
        feature: Optional[FeatureKeyword]
    ) -> str:
        """動的指示"""
        instructions = []

        # 特集キーワード処理
        if feature:
            instructions.append(f"""## 【重要】特集掲載条件の厳守

以下の掲載条件を絶対に満たしてください:

{feature.condition}

この条件は最優先事項として考慮してください。
特集キーワード「{feature.keyword}」を適切にタイトルに含めてください。""")

        # 季節指定処理
        if season and season in SEASON_KEYWORDS:
            season_info = SEASON_KEYWORDS[season]
            season_kws = "、".join(season_info["keywords"])
            instructions.append(f"""## 【季節指定】

ユーザー指定の「{season_info['name']}」を強く意識し、全ての要素にその季節感を
反映させてください。

季節関連キーワード例: {season_kws}
タイトルに1つ以上の季節キーワードを含めてください。""")
        else:
            instructions.append("""## 季節指定

特定のシーズン指定はありません。""")

        return "\n\n".join(instructions)

    def _build_reference_data(self, scraped_titles: List[str]) -> str:
        """参考データ"""
        # 最大50件まで使用
        titles_sample = scraped_titles[:50] if scraped_titles else []

        if titles_sample:
            titles_text = "\n".join([f"- {title}" for title in titles_sample])

            return f"""# 参考データ（HotPepper Beautyの実例）

以下は実際のヘアスタイルタイトルの例です。これらのスタイルやパターンを参考にしてください:

{titles_text}

**注意**: 上記のタイトルはあくまで参考です。そのままコピーせず、新しいオリジナルなタイトルを生成してください。"""
        else:
            return """# 参考データ

参考となる既存タイトルは見つかりませんでした。
あなたの知識と経験に基づいて、魅力的なテンプレートを生成してください。"""

    def _build_guidelines(self, gender: str) -> str:
        """生成ガイドライン"""
        if gender == "ladies":
            title_example = "◎小顔×韓国風◎20代30代×くびれヘア×ブリーチなし"
            menu_example = "カット+イルミナカラー+サロントリートメント+前髪カット込み"
            comment_example = """小顔効果抜群の韓国風くびれヘアで、輪郭をカバーしながらトレンド感もバッチリ！
ブリーチなしでダメージレスなのに、透明感あふれる仕上がりに。
20代30代の大人女性に大人気のスタイルです。"""
            hashtag_example = '["小顔ヘア", "韓国風ヘア", "くびれヘア", "ブリーチなし", "イルミナカラー", "20代", "30代", "透明感カラー"]'
        else:
            title_example = "◎王道×ビジネス◎20代30代×ツーブロック×刈り上げ"
            menu_example = "カット+ツーブロック+スタイリング+眉カット込み"
            comment_example = """ビジネスシーンでも好印象な王道ツーブロックスタイル。
刈り上げでスッキリ爽やかな印象に。スタイリングも簡単で、
忙しい朝でも決まる！20代30代の働く男性に最適です。"""
            hashtag_example = '["ツーブロック", "刈り上げ", "ビジネスヘア", "メンズヘア", "20代", "30代", "爽やかヘア", "簡単スタイリング"]'

        return f"""# 生成ガイドライン

## タイトル（27-30文字）

**ルール**:
- 5つ以上のキーワード必須
- 強調に「◎」、並列に「×」を使用
- ターゲット層を明示（例: 20代30代）
- 固有名詞（サロン名など）は禁止
- 文字数: 27-30文字（厳密に近づける）

**良い例**:
{title_example}

## メニュー（45-50文字）

**ルール**:
- 具体的な施術内容をすべて含める
- 付加価値（○○込み）を提案
- トレンド施術名を使用
- 文字数: 45-50文字

**良い例**:
{menu_example}

## コメント（90-120文字）

**ルール**:
- 施術による具体的な効果を提示
- 悩みの解決策を明示
- 文字数: 90-120文字（厳守）

**良い例**:
{comment_example}

## ハッシュタグ（7-10個、各20文字以内）

**ルール**:
- トレンドや施術内容に関連
- 「#」を含めず文字列配列で出力
- 各ワード20文字以内
- 7-10個を目安

**良い例**:
{hashtag_example}"""

    def _build_output_format(self) -> str:
        """出力形式"""
        return """# 出力形式

**JSON形式（厳格）**:

純粋なJSON配列のみを出力してください。
マークダウンのコードブロック（```）や追加の説明文は一切含めないでください。

必ず以下の形式で出力してください:

[
  {
    "title": "【タイトル】",
    "menu": "【メニュー】",
    "comment": "【コメント】",
    "hashtag": ["タグ1", "タグ2", "タグ3", ...]
  },
  {
    "title": "【タイトル】",
    "menu": "【メニュー】",
    "comment": "【コメント】",
    "hashtag": ["タグ1", "タグ2", "タグ3", ...]
  }
]

**重要**:
- 配列の開始 `[` と終了 `]` を忘れずに含めてください
- 各オブジェクトは `,` で区切ってください
- 最後のオブジェクトの後に `,` を付けないでください
- 純粋なJSONのみを出力してください"""

    def _calculate_pv_distribution(
        self, count: int, pv_keywords: list[str]
    ) -> list[tuple[str, int]]:
        """
        PVキーワードの配分を計算

        基準: count=20のとき各2件（合計10件 = 50%）
        count未満の場合は比率で按分

        Args:
            count: 生成件数
            pv_keywords: PVキーワードリスト

        Returns:
            (キーワード, 件数) のリスト（件数0は除外）
        """
        if not pv_keywords:
            return []

        total_pv = count // 2
        if total_pv == 0:
            return []

        num_keywords = len(pv_keywords)
        per_keyword = total_pv // num_keywords
        remainder = total_pv % num_keywords

        distribution = []
        for i, kw in enumerate(pv_keywords):
            kw_count = per_keyword + (1 if i < remainder else 0)
            if kw_count > 0:
                distribution.append((kw, kw_count))

        return distribution

    def _build_pv_keywords_section(self, keyword: str, count: int) -> str:
        """
        PVキーワード指示セクションを構築

        Args:
            keyword: ユーザー入力キーワード
            count: 生成件数

        Returns:
            プロンプトセクション文字列（配分なしの場合は空文字列）
        """
        distribution = self._calculate_pv_distribution(count, PV_KEYWORDS)

        if not distribution:
            return ""

        distribution_lines = []
        for pv_kw, pv_count in distribution:
            distribution_lines.append(
                f"- 「{pv_kw}」をタイトルに含むテンプレート: {pv_count}件"
            )

        distribution_text = "\n".join(distribution_lines)
        total_pv = sum(c for _, c in distribution)
        remaining = count - total_pv

        return f"""## 【PVキーワード指定】

生成する{count}件のうち、以下のPVキーワードを「タイトル」に必ず含めてください。
ユーザーキーワード「{keyword}」と併用し、両方をタイトルに盛り込んでください。

{distribution_text}
- PVキーワードなし（「{keyword}」のみ）: {remaining}件

**例**: ユーザーキーワード「{keyword}」+ PVキーワード「ブリーチなしカラー」の場合
→ 「◎{keyword}×ブリーチなしカラー◎20代30代×韓国風」

**注意**:
- PVキーワードは「タイトル」のみに含めてください（メニュー・コメント・ハッシュタグは自由）
- PVキーワードも「5つ以上のキーワード」ルールの1つとしてカウントされます
- 各PVキーワードの指定件数を正確に守ってください"""
