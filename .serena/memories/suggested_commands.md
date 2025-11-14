# 推奨コマンド

## 開発環境セットアップ

### 仮想環境の作成と有効化
```bash
python3 -m venv .venv
source .venv/bin/activate  # macOS/Linux
# venv\Scripts\activate  # Windows
```

### 依存関係のインストール
```bash
pip install -r requirements.txt
```

### 環境変数の設定
```bash
cp .env.example .env
# .envファイルを編集して必要な環境変数を設定
```

## アプリケーションの実行

### 開発サーバーの起動
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 本番環境での起動（リロードなし）
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## テスト

### 全テストの実行
```bash
pytest
```

### カバレッジ付きテスト実行
```bash
pytest --cov=app --cov-report=html
```

### カバレッジレポート付きテスト（詳細）
```bash
pytest --cov=app --cov-report=html --cov-report=term-missing
```

### 特定のテストファイルを実行
```bash
pytest tests/test_api.py
pytest tests/test_services.py
```

### 詳細モードでテスト実行
```bash
pytest -v
```

## コード品質チェック

### 現時点では以下のツールは設定されていない
- Linter（flake8, pylint等）の設定ファイルなし
- Formatter（black, autopep8等）の設定ファイルなし
- Type checker（mypy等）の設定ファイルなし
- Pre-commit hooksの設定なし

※必要に応じて追加を検討

## Git操作

### ステータス確認
```bash
git status
```

### 変更のコミット
```bash
git add .
git commit -m "commit message"
```

### リモートへプッシュ
```bash
git push origin main
```

## システムユーティリティ（macOS/Darwin）

### ディレクトリ一覧表示
```bash
ls -la
```

### ファイル検索
```bash
find . -name "*.py"
```

### パターン検索
```bash
grep -r "pattern" app/
```

### ディレクトリ移動
```bash
cd /path/to/directory
```

## API関連

### APIドキュメント確認
- アプリケーション起動後、ブラウザで http://localhost:8000/docs にアクセス
- ReDoc: http://localhost:8000/redoc

### 手動APIテスト（curl）
```bash
curl -X POST "http://localhost:8000/api/generate" \
  -H "Content-Type: application/json" \
  -d '{"keyword":"小顔","gender":"ladies","season":"spring","count":20}'
```

## データ管理

### バックアップディレクトリの確認
```bash
ls -la data/backups/
```

### 特集キーワードファイルの確認
```bash
cat data/features.json
```

## デプロイ

### Renderへのデプロイ
- render.yamlが自動的に使用される
- 環境変数を事前に設定すること
