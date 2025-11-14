# コードスタイルと規約

## 言語
- Python 3.10以上

## ファイル構成
- パッケージごとに`__init__.py`を配置
- モジュールはスネークケース（例: `template_service.py`）
- クラスはパスカルケース（例: `GeminiClient`, `HotPepperScraper`）

## 命名規則
- **クラス名**: パスカルケース（例: `GenerateRequest`, `TemplateService`）
- **関数/メソッド名**: スネークケース（例: `generate_templates`, `scrape_titles`）
- **変数名**: スネークケース（例: `base_url`, `max_pages`）
- **定数**: 大文字スネークケース（例: `SEASON_KEYWORDS`, `GEMINI_MODEL`）
- **プライベート**: アンダースコアプレフィックスは使用されていない（明示的なprivate修飾はなし）

## ドキュメント
- **モジュールdocstring**: 日本語で記述（例: `"""アプリケーション設定管理"""`）
- **クラスdocstring**: 日本語で記述（例: `"""アプリケーション設定"""`）
- **型ヒント**: 積極的に使用（Pydanticモデル、関数の引数・戻り値）
  - 例: `async def scrape_titles(self, keyword: str, gender: str) -> list[str]:`

## 型ヒントの使用
- **すべての関数/メソッド**: 引数と戻り値に型ヒントを付与
- **Pydanticモデル**: フィールドに型を明示
- **Optional型**: `Optional[T]`または`T | None`を使用
- **List/Dict**: `list[str]`, `dict[str, Any]`の形式

## インポート順序
1. 標準ライブラリ
2. サードパーティライブラリ
3. ローカルインポート

例:
```python
from pydantic_settings import BaseSettings
from typing import Optional
import os
```

## ログ出力
- `logging`モジュールを使用
- ロガー名: `__name__`
- 例: `logger = logging.getLogger(__name__)`
- ログレベル: 環境変数`LOG_LEVEL`で制御（デフォルト: INFO）

## 非同期処理
- 非同期関数には`async def`を使用
- `await`キーワードで非同期呼び出し
- aiohttpセッション管理: `async with`

## 設定管理
- Pydantic Settingsを使用
- 環境変数は`.env`ファイルから読み込み
- `model_config`で設定を定義

## エラーハンドリング
- `try-except`ブロックでキャッチ
- ログ出力して適切にエラー情報を記録
- HTTPExceptionでAPIエラーを返却

## データバリデーション
- Pydanticモデルを使用
- 自動バリデーションと型変換

## コメント
- 複雑なロジックには日本語コメント
- 設定値には説明コメント（例: `GEMINI_THINKING_BUDGET: int = 0  # 高速化設定`）

## CLAUDE.md準拠
- 明示的に指示されていない変更は行わない
- UI/UXデザインの変更は事前承認が必要
- 技術スタックのバージョン変更は承認が必要
- 実装前に重複チェックを実施
