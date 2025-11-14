# ヘアスタイルタイトルジェネレーター要件定義書

## 1. プロジェクト概要

### 1.1 プロジェクト名
ヘアスタイルタイトルジェネレーター

### 1.2 目的
美容サロンオーナーの業務効率化を目的とし、HotPepper Beautyへの掲載コンテンツ（タイトル、メニュー、コメント、ハッシュタグ）をAIが自動生成することで、マーケティング業務の時間削減と品質向上を実現する。

### 1.3 想定ユーザー
- **プライマリユーザー**: 美容サロンのオーナー
- **利用シーン**: 新規ヘアスタイルの掲載準備、季節ごとのプロモーション企画

### 1.4 ビジネス価値
- コンテンツ作成時間の大幅削減（推定70-80%削減）
- トレンドを反映した高品質なコピーの提供
- HotPepper Beauty掲載コンテンツの品質向上による集客効果の向上

---

## 2. システム構成

### 2.1 技術スタック

#### フロントエンド
- **HTML5 / CSS3 / JavaScript (ES6+)**
- **UIフレームワーク**: Bootstrap 5 または Tailwind CSS（推奨）
- **アイコン**: Font Awesome または Google Material Icons

#### バックエンド
- **言語**: Python 3.10以上
- **Webフレームワーク**: **FastAPI** （推奨理由後述）
- **非同期処理**: asyncio, aiohttp
- **Webスクレイピング**: BeautifulSoup4, aiohttp

#### AI/API
- **AIモデル**: Google Gemini 2.5 Flash
- **設定**: `thinking_budget=0`（高速化設定）

#### その他
- **設定管理**: python-dotenv（環境変数管理）
- **データ形式**: JSON（特集キーワード管理）
- **デプロイ**: Render

### 2.2 FastAPI選定理由
1. **非同期処理のネイティブサポート**: スクレイピングの並行実行に最適
2. **高速**: Flaskと比較して約2-3倍のパフォーマンス
3. **型安全性**: Pydanticによるバリデーション
4. **自動ドキュメント生成**: Swagger UI / ReDocが標準搭載
5. **モダンな設計**: Python 3.10+の機能を最大限活用
6. **管理画面実装の容易性**: 独自の管理UIを構築しやすい

---

## 3. 機能要件

### 3.1 コア機能：AIテンプレート生成

#### 3.1.1 機能概要
ユーザーが指定したキーワード、性別、季節に基づき、AI（Google Gemini）がヘアサロンのマーケティング用テンプレートを自動生成する。

#### 3.1.2 入力項目
| 項目 | 形式 | 必須 | 備考 |
|------|------|------|------|
| キーワード | テキスト入力 | ○ | 手入力または特集キーワードから選択可能 |
| 性別 | ラジオボタン | ○ | レディース / メンズ |
| 季節 | ドロップダウン | × | 春 / 梅雨 / 夏 / 秋 / 冬 / 年末年始 / 指定なし |
| 生成数 | 数値入力 | × | デフォルト: 20件、範囲: 1-50件 |

#### 3.1.3 出力項目
各テンプレートは以下の4要素で構成：

| 要素 | 文字数制約 | 詳細 |
|------|-----------|------|
| タイトル | 27-30文字 | 5つ以上のキーワードを含む |
| メニュー | 45-50文字 | 具体的な施術内容 |
| コメント | 90-120文字 | 効果や悩みの解決策 |
| ハッシュタグ | 7-10個（各20文字以内） | トレンドや施術内容に関連 |

#### 3.1.4 データソース
- HotPepper Beautyから**リアルタイムスクレイピング**した既存ヘアスタイルタイトルを参考情報として使用
- スクレイピング結果はセッションごとに破棄（永続化しない）

---

### 3.2 特集キーワード機能（Beauty Selection連動）

#### 3.2.1 機能概要
外部JSONファイルで管理された「特集キーワード」を使用することで、特定の掲載条件に適合したテンプレートを生成する。

#### 3.2.2 特集キーワードデータ構造
```json
{
  "features": [
    {
      "id": "unique_id_001",
      "name": "小顔特集",
      "keyword": "小顔",
      "gender": "ladies",
      "condition": "スタイル名に『小顔』という文言を入れること。小顔効果を強調する表現を使用すること。",
      "enabled": true,
      "created_at": "2025-01-01T00:00:00Z",
      "updated_at": "2025-01-01T00:00:00Z"
    }
  ]
}
```

| フィールド | 型 | 必須 | 説明 |
|-----------|---|------|------|
| id | string | ○ | 一意識別子 |
| name | string | ○ | 特集名（UI表示用） |
| keyword | string | ○ | 検索キーワード |
| gender | enum | ○ | "ladies" / "mens" / "both" |
| condition | string | ○ | AIへの掲載条件指示 |
| enabled | boolean | ○ | 有効/無効フラグ |
| created_at | datetime | ○ | 作成日時 |
| updated_at | datetime | ○ | 更新日時 |

#### 3.2.3 UI動作

**動的表示ロジック**
1. ユーザーが性別（レディース/メンズ）を選択
2. 選択された性別に対応する特集キーワードのみをボタンとして表示
3. `gender: "both"` の場合は両方で表示

**ワンクリック選択**
1. 特集キーワードボタンをクリック
2. キーワード入力欄に自動設定
3. 対応する性別ラジオボタンも自動選択

**強化プロンプト適用**
- 特集キーワード使用時、`condition`フィールドの内容がAIプロンプトに追加
- 通常キーワードとの混在時も特集キーワードを優先的に認識

#### 3.2.4 混在処理ロジック
```
入力: "小顔 レイヤー ボブ"
- 「小顔」が特集キーワードとして認識
- 特集の`condition`を適用
- 残りのキーワード（レイヤー、ボブ）も考慮
```

---

### 3.3 Webスクレイピング機能

#### 3.3.1 対象サイト
**HotPepper Beauty ヘアカタログ**

- レディースURL: `https://beauty.hotpepper.jp/CSP/bt/hairCatalogSearch/ladys/condtion/`
- メンズURL: `https://beauty.hotpepper.jp/CSP/bt/hairCatalogSearch/mens/condtion/`

#### 3.3.2 URL構築ルール

**キーワード指定**
```
https://beauty.hotpepper.jp/CSP/bt/hairCatalogSearch/{gender}/condtion/?keyword={encoded_keyword}
```

**ページネーション**
```
https://beauty.hotpepper.jp/CSP/bt/hairCatalogSearch/{gender}/condtion/?keyword={encoded_keyword}&pn={page_number}
```

#### 3.3.3 CSSセレクタ

| 対象 | セレクタ | 用途 |
|------|---------|------|
| スタイルタイトル | `#jsiHoverAlphaLayerScope > li > div.mT5 > a > p > span` | タイトルテキスト取得 |
| 次ページボタン | `#searchList > div:nth-child(2) > div.pT5.pr.cFix > div > ul > li.pa.top0.right0.afterPage > a` | ページネーション判定 |

#### 3.3.4 スクレイピング設定

| 設定項目 | デフォルト値 | 説明 |
|---------|-------------|------|
| MAX_SCRAPING_PAGES | 5 | 最大スクレイピングページ数 |
| SCRAPING_DELAY | 1.0秒 | ページ間の待機時間（レートリミット） |
| REQUEST_TIMEOUT | 10秒 | リクエストタイムアウト |
| USER_AGENT | カスタム設定 | スクレイピング時のUser-Agent |

**環境変数での設定例**
```env
MAX_SCRAPING_PAGES=5
SCRAPING_DELAY=1.0
REQUEST_TIMEOUT=10
```

#### 3.3.5 非同期スクレイピング仕様

```python
async def scrape_titles(keyword: str, gender: str) -> List[str]:
    """
    非同期でHotPepper Beautyからタイトルを収集
    
    処理フロー:
    1. 各ページを非同期で取得（aiohttp使用）
    2. 設定された遅延時間を挟む（サーバー負荷軽減）
    3. CSSセレクタでタイトルを抽出
    4. 最大ページ数または次ページなしで終了
    """
```

---

### 3.4 フロントエンド機能（UI/UX）

#### 3.4.1 入力インターフェース

**レイアウト構成**
```
┌─────────────────────────────────────┐
│  [特集キーワードボタン群]            │
├─────────────────────────────────────┤
│  キーワード: [_________________]     │
│  性別: ○レディース ○メンズ          │
│  季節: [▼春/梅雨/夏/秋/冬...]       │
│  生成数: [20__] 件                  │
│  [生成開始]ボタン                    │
└─────────────────────────────────────┘
```

**バリデーション**
- キーワード未入力時: エラーメッセージ表示
- 生成数範囲外: 自動補正またはエラー表示

#### 3.4.2 ローディングと進捗表示

**表示要素**
1. **ローディングスピナー**: 処理中の視覚的フィードバック
2. **プログレスバー**: 処理進捗を0-100%で表示
3. **ステータステキスト**: 現在の処理内容を表示

**進捗ステータス例**
```
[■■■■■■░░░░] 60% - テンプレート生成中...
```

**ステータスメッセージ**
- "スクレイピング準備中..."
- "HotPepper Beautyからデータ取得中... (1/5ページ)"
- "タイトル解析中..."
- "AIテンプレート生成中... (5/20件)"
- "生成完了！"

#### 3.4.3 結果表示

**カード表示形式**
```
┌─────────────────────────────────────┐
│  テンプレート #1               [コピー]│
├─────────────────────────────────────┤
│  タイトル (28/30)          [📋コピー] │
│  [テキストエリア]                    │
│                                     │
│  メニュー (47/50)          [📋コピー] │
│  [テキストエリア]                    │
│                                     │
│  コメント (115/120)        [📋コピー] │
│  [テキストエリア]                    │
│                                     │
│  ハッシュタグ (8個)         [📋コピー] │
│  [テキストエリア]                    │
└─────────────────────────────────────┘
```

#### 3.4.4 ページネーション

**仕様**
- 1ページあたり: 6件表示
- ページャー形式: `< 1 2 3 4 >` 形式
- 現在ページ: ハイライト表示

#### 3.4.5 インライン編集機能

**テキストエリア仕様**
- 各フィールド独立したtextarea要素
- リサイズ可能
- フォーカス時にボーダーハイライト

**リアルタイム文字数カウンター**

| 状態 | 文字数範囲 | 表示色 | 動作 |
|------|-----------|--------|------|
| 正常 | 目標範囲内 | 緑色 | - |
| 警告 | 目標±3文字 | 黄色 | - |
| エラー | 上限超過 | 赤色 | 太字表示 |

**文字数制約**
- タイトル: 30文字（推奨27-30）
- メニュー: 50文字（推奨45-50）
- コメント: 120文字（推奨90-120）
- ハッシュタグ: 各20文字

#### 3.4.6 コピー機能

**3段階のコピー機能**

1. **フィールドごとコピー**
   - ボタン配置: 各フィールド右上
   - 動作: 該当フィールドのテキストのみをクリップボードにコピー
   - フィードバック: 「コピーしました」トースト表示

2. **カードごとコピー**
   - ボタン配置: カードヘッダー右上
   - 動作: 1つのテンプレート全体（4要素）をフォーマット付きでコピー
   - フォーマット例:
   ```
   タイトル: ◎小顔×韓国風◎20代30代×くびれヘア×ブリーチなし
   メニュー: カット+カラー+トリートメント込み
   コメント: 小顔効果抜群の韓国風くびれヘア...
   ハッシュタグ: #小顔ヘア #韓国風ヘア #くびれヘア ...
   ```

3. **全件一括コピー**
   - ボタン配置: 結果表示エリア上部
   - 動作: 生成された全テンプレートをフォーマット付きでコピー
   - 区切り: テンプレート間に `---` を挿入

#### 3.4.7 エクスポート機能

**対応形式**

1. **CSV形式**
   - ヘッダー: `タイトル,メニュー,コメント,ハッシュタグ`
   - ハッシュタグ: スペース区切りで1セルに格納
   - ファイル名: `templates_YYYYMMDD_HHMMSS.csv`

2. **TXT形式**
   - カードごとコピーと同じフォーマット
   - テンプレート間を`---`で区切り
   - ファイル名: `templates_YYYYMMDD_HHMMSS.txt`

**ダウンロード動作**
- ブラウザのダウンロード機能を使用
- 文字コード: UTF-8 BOM付き（Excel対応）

#### 3.4.8 エラーハンドリング

**エラー表示パターン**

| エラー種別 | 表示方法 | メッセージ例 |
|-----------|---------|-------------|
| 入力エラー | モーダルまたはインラインメッセージ | "キーワードを入力してください" |
| スクレイピングエラー | トースト通知 | "データ取得に失敗しました。時間をおいて再試行してください" |
| APIエラー | モーダル | "AI生成に失敗しました。APIキーを確認してください" |
| 該当なし | インライン警告 | "該当するスタイルが見つかりませんでした" |

---

### 3.5 特集キーワード管理画面

#### 3.5.1 機能概要
開発者またはサロンオーナーが特集キーワードをWeb UIから管理できる機能。

#### 3.5.2 画面構成

**一覧画面**
```
┌─────────────────────────────────────────────────┐
│  特集キーワード管理                [+ 新規追加]   │
├─────────────────────────────────────────────────┤
│  ID  | 特集名 | キーワード | 性別 | 有効 | 操作  │
│  001 | 小顔特集| 小顔    | L   | ✓   | [編集][削除]│
│  002 | 韓国風 | 韓国風   | Both| ✓   | [編集][削除]│
└─────────────────────────────────────────────────┘
```

**新規追加/編集画面**
```
┌─────────────────────────────────────┐
│  特集キーワード編集                  │
├─────────────────────────────────────┤
│  特集名: [___________________]      │
│  キーワード: [___________________]  │
│  性別: ○レディース ○メンズ ○両方   │
│  掲載条件:                          │
│  [________________________________] │
│  [________________________________] │
│  [________________________________] │
│  有効: ☑ 有効にする                 │
│                                     │
│  [キャンセル]  [保存]               │
└─────────────────────────────────────┘
```

#### 3.5.3 CRUD操作

| 操作 | エンドポイント | メソッド | 説明 |
|------|--------------|---------|------|
| 一覧取得 | `/admin/features` | GET | 全特集キーワード取得 |
| 新規追加 | `/admin/features` | POST | 新しい特集キーワード追加 |
| 詳細取得 | `/admin/features/{id}` | GET | 特定の特集キーワード取得 |
| 更新 | `/admin/features/{id}` | PUT | 既存の特集キーワード更新 |
| 削除 | `/admin/features/{id}` | DELETE | 特集キーワード削除 |

#### 3.5.4 バリデーション

**必須チェック**
- 特集名: 1文字以上、50文字以内
- キーワード: 1文字以上、30文字以内
- 性別: "ladies" / "mens" / "both"
- 掲載条件: 1文字以上、500文字以内

**重複チェック**
- 同じキーワード+性別の組み合わせは登録不可

#### 3.5.5 データ永続化
- JSONファイル: `data/features.json`
- バックアップ: 更新時に自動バックアップ作成（`data/backups/features_YYYYMMDD_HHMMSS.json`）

---

### 3.6 AIプロンプト生成ロジック

#### 3.6.1 プロンプト構造

**基本構成**
```
1. 役割定義（ペルソナ設定）
2. タスク定義と主要ルール
3. 動的指示（条件分岐）
4. 入力データ（コンテキスト）
5. 各要素の生成ガイドライン
6. 出力形式指定
```

#### 3.6.2 役割定義（ペルソナ）

**レディース用**
```
あなたは日本のレディース美容トレンドに詳しく、魅力的なコピーライティングが得意な
プロのマーケターです。HotPepper Beautyの人気サロンで使われる効果的なキャッチコピーの
特徴を熟知しています。
```

**メンズ用**
```
あなたは日本のメンズ美容トレンドに詳しく、魅力的なコピーライティングが得意な
プロのマーケターです。HotPepper Beautyの人気サロンで使われる効果的なキャッチコピーの
特徴を熟知しています。
```

#### 3.6.3 タスク定義と主要ルール

**【最重要ルール】**
```
生成する「タイトル」には、入力されたキーワード「{keyword}」を含め、
合計で「必ず5つ以上」のキーワード（例: ブリーチなし、20代30代、韓国風など）を
盛り込むことが厳格に要求されます。
```

#### 3.6.4 動的指示（条件分岐）

**A. 特集キーワード単独使用時**
```python
if is_feature_keyword and not has_mixed_keywords:
    prompt += """
    【重要】特集掲載条件の厳守
    以下の掲載条件を絶対に満たしてください：
    {feature_condition}
    
    この条件は最優先事項として考慮してください。
    """
```

**B. 特集キーワード + 通常キーワード混在時**
```python
if is_feature_keyword and has_mixed_keywords:
    prompt += """
    【重要】混在キーワード処理
    特集キーワード「{feature_keyword}」の条件を最優先としつつ、
    他のキーワード要素「{other_keywords}」も適切に組み込んでください。
    
    特集掲載条件：
    {feature_condition}
    """
```

**C. 季節指定時**
```python
if season:
    prompt += """
    ユーザー指定の「{season_name}」を強く意識し、全ての要素にその季節感を
    反映させてください。
    
    季節関連キーワード例: {season_keywords}
    タイトルに1つ以上の季節キーワードを含めてください。
    """
```

**D. 季節指定なし**
```python
else:
    prompt += """
    特定のシーズン指定はありません。
    """
```

#### 3.6.5 各要素の生成ガイドライン

**タイトル（27-30文字）**
```
構成: [年代]+[印象]+[髪型]+[◎強調]+[色/技術]

ルール:
- 5つ以上のキーワード必須
- 強調に「◎」、並列に「×」を使用
- ターゲット層を明示（例: 20代30代）
- 固有名詞（サロン名など）は禁止
- 文字数: 27-30文字（厳密に近づける）

良い例（レディース）:
◎小顔×韓国風◎20代30代×くびれヘア×ブリーチなし

良い例（メンズ）:
◎王道×ビジネス◎20代30代×ツーブロック×刈り上げ
```

**メニュー（45-50文字）**
```
ルール:
- 具体的な施術内容をすべて含める
- 付加価値（○○込み）を提案
- トレンド施術名を使用
- 文字数: 45-50文字

良い例（レディース）:
カット+イルミナカラー+サロントリートメント+前髪カット込み

良い例（メンズ）:
カット+ツーブロック+スタイリング+眉カット込み
```

**コメント（90-120文字）**
```
ルール:
- 施術による具体的な効果を提示
- 悩みの解決策を明示
- 文字数: 90-120文字（厳守）

良い例（レディース）:
小顔効果抜群の韓国風くびれヘアで、輪郭をカバーしながらトレンド感もバッチリ！
ブリーチなしでダメージレスなのに、透明感あふれる仕上がりに。
20代30代の大人女性に大人気のスタイルです。

良い例（メンズ）:
ビジネスシーンでも好印象な王道ツーブロックスタイル。
刈り上げでスッキリ爽やかな印象に。スタイリングも簡単で、
忙しい朝でも決まる！20代30代の働く男性に最適です。
```

**ハッシュタグ（7-10個、各20文字以内）**
```
ルール:
- トレンドや施術内容に関連
- 「#」を含めず文字列配列で出力
- 各ワード20文字以内
- 7-10個を目安

良い例（レディース）:
["小顔ヘア", "韓国風ヘア", "くびれヘア", "ブリーチなし", 
 "イルミナカラー", "20代", "30代", "透明感カラー"]

良い例（メンズ）:
["ツーブロック", "刈り上げ", "ビジネスヘア", "メンズヘア", 
 "20代", "30代", "爽やかヘア", "簡単スタイリング"]
```

#### 3.6.6 出力形式

**JSON形式（厳格）**
```json
[
  {
    "title": "【タイトル】",
    "menu": "【メニュー】",
    "comment": "【コメント】",
    "hashtag": ["タグ1", "タグ2", "タグ3", ...]
  },
  ...
]
```

**重要事項**
- 純粋なJSON配列のみを出力
- マークダウンのコードブロック（```）は不要
- 追加の説明文は一切含めない

---

## 4. 非機能要件

### 4.1 パフォーマンス

#### 4.1.1 レスポンスタイム
- **目標値**: 定義なし（自然なレスポンスを提供）
- **スクレイピング**: 1ページあたり1-2秒（設定可能）
- **AI生成**: Gemini APIのレスポンス時間に依存（通常5-15秒）

#### 4.1.2 スループット
- **同時接続数**: 制限なし（Renderの制約に依存）
- **リクエスト制限**: なし

### 4.2 可用性

#### 4.2.1 稼働率
- **目標**: 99%（Renderのアップタイム）
- **メンテナンス**: 予告なし（サーバーレス）

#### 4.2.2 エラーハンドリング

**スクレイピングエラー**
```python
# リトライロジック
MAX_RETRIES = 3
RETRY_DELAY = 2  # 秒

for attempt in range(MAX_RETRIES):
    try:
        result = await scrape_page(url)
        return result
    except Exception as e:
        if attempt < MAX_RETRIES - 1:
            await asyncio.sleep(RETRY_DELAY)
        else:
            raise ScrapingError("スクレイピングに失敗しました")
```

**APIエラー**
- Gemini APIタイムアウト: 30秒
- レスポンス異常時: エラーメッセージをUI表示
- レート制限時: 適切な待機後リトライ

### 4.3 セキュリティ

#### 4.3.1 環境変数管理
```env
# 必須環境変数
GEMINI_API_KEY=your_api_key_here
SECRET_KEY=your_secret_key_here

# オプション環境変数
MAX_SCRAPING_PAGES=5
SCRAPING_DELAY=1.0
REQUEST_TIMEOUT=10
```

#### 4.3.2 入力検証
- XSS対策: HTMLエスケープ処理
- インジェクション対策: Pydanticバリデーション
- CSRF対策: トークン検証（POST/PUT/DELETE）

#### 4.3.3 アクセス制御
- 管理画面: Basic認証またはAPIキー認証
- 環境変数: `ADMIN_USERNAME`, `ADMIN_PASSWORD`

### 4.4 保守性

#### 4.4.1 ログ記録
```python
# ログレベル
DEBUG: 詳細なデバッグ情報
INFO: 通常の動作ログ
WARNING: 警告（リトライ、タイムアウト等）
ERROR: エラー（スクレイピング失敗、API失敗等）
CRITICAL: 致命的エラー（起動失敗等）
```

**ログ出力先**
- 開発環境: コンソール
- 本番環境: Renderログストリーム

#### 4.4.2 設定ファイル管理
```
project/
├── .env                    # 環境変数（Gitignore対象）
├── .env.example           # 環境変数のテンプレート
├── config.py              # アプリケーション設定
└── data/
    ├── features.json      # 特集キーワードデータ
    └── backups/          # 自動バックアップ
```

---

## 5. データ設計

### 5.1 JSONデータ構造

#### 5.1.1 特集キーワードデータ（features.json）

```json
{
  "version": "1.0",
  "last_updated": "2025-01-15T00:00:00Z",
  "features": [
    {
      "id": "ftr_20250115_001",
      "name": "小顔特集",
      "keyword": "小顔",
      "gender": "ladies",
      "condition": "スタイル名に『小顔』という文言を入れること。小顔効果を強調する表現を使用すること。",
      "enabled": true,
      "created_at": "2025-01-15T00:00:00Z",
      "updated_at": "2025-01-15T00:00:00Z"
    },
    {
      "id": "ftr_20250115_002",
      "keyword": "韓国風",
      "gender": "both",
      "condition": "韓国風の特徴（透明感、くびれ、ヨシンモリなど）を強調すること。",
      "enabled": true,
      "created_at": "2025-01-15T00:00:00Z",
      "updated_at": "2025-01-15T00:00:00Z"
    }
  ]
}
```

#### 5.1.2 季節データ（設定ファイル内定義）

```python
SEASONS = {
    "spring": {
        "name": "春",
        "keywords": ["春カラー", "桜カラー", "ピンク系", "フェミニン"]
    },
    "rainy": {
        "name": "梅雨",
        "keywords": ["まとまり", "湿気対策", "スタイリング簡単"]
    },
    "summer": {
        "name": "夏",
        "keywords": ["夏カラー", "爽やか", "涼しげ", "透明感"]
    },
    "autumn": {
        "name": "秋",
        "keywords": ["秋カラー", "落ち着き", "大人っぽい", "ブラウン系"]
    },
    "winter": {
        "name": "冬",
        "keywords": ["冬カラー", "艶感", "上品", "ダーク系"]
    },
    "yearend": {
        "name": "年末年始",
        "keywords": ["パーティー", "華やか", "特別感", "イメチェン"]
    }
}
```

### 5.2 API リクエスト/レスポンス

#### 5.2.1 テンプレート生成API

**エンドポイント**: `POST /api/generate`

**リクエスト**
```json
{
  "keyword": "小顔",
  "gender": "ladies",
  "season": "spring",
  "count": 20
}
```

**レスポンス（成功）**
```json
{
  "status": "success",
  "data": {
    "templates": [
      {
        "title": "◎小顔×韓国風◎20代30代×くびれヘア×ブリーチなし",
        "menu": "カット+イルミナカラー+サロントリートメント+前髪カット込み",
        "comment": "小顔効果抜群の韓国風くびれヘアで...",
        "hashtag": ["小顔ヘア", "韓国風ヘア", "くびれヘア", ...]
      },
      ...
    ],
    "count": 20,
    "scraped_titles_count": 150,
    "generation_time": 12.5
  }
}
```

**レスポンス（エラー）**
```json
{
  "status": "error",
  "error": {
    "code": "SCRAPING_FAILED",
    "message": "スクレイピングに失敗しました",
    "details": "タイムアウトが発生しました"
  }
}
```

#### 5.2.2 特集キーワード管理API

**一覧取得**: `GET /admin/features`
```json
{
  "status": "success",
  "data": {
    "features": [ ... ],
    "count": 25
  }
}
```

**新規追加**: `POST /admin/features`
```json
// Request
{
  "name": "小顔特集",
  "keyword": "小顔",
  "gender": "ladies",
  "condition": "スタイル名に『小顔』という文言を入れること。",
  "enabled": true
}

// Response
{
  "status": "success",
  "data": {
    "id": "ftr_20250115_003",
    "created_at": "2025-01-15T10:30:00Z"
  }
}
```

---

## 6. システムアーキテクチャ

### 6.1 ディレクトリ構成

```
hair-salon-ai-template/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPIアプリケーション
│   ├── api/
│   │   ├── __init__.py
│   │   ├── generate.py            # テンプレート生成API
│   │   └── admin.py               # 管理API
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py              # 設定管理
│   │   ├── gemini.py              # Gemini API連携
│   │   └── scraper.py             # スクレイピングロジック
│   ├── models/
│   │   ├── __init__.py
│   │   ├── request.py             # リクエストモデル
│   │   ├── response.py            # レスポンスモデル
│   │   └── feature.py             # 特集キーワードモデル
│   ├── services/
│   │   ├── __init__.py
│   │   ├── template_service.py    # テンプレート生成サービス
│   │   └── feature_service.py     # 特集キーワード管理サービス
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── prompt_builder.py      # プロンプト生成
│   │   └── validators.py          # バリデーション
│   └── static/
│       ├── css/
│       │   └── styles.css
│       ├── js/
│       │   └── app.js
│       └── index.html
├── data/
│   ├── features.json              # 特集キーワードデータ
│   └── backups/                   # 自動バックアップ
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_scraper.py
│   └── test_gemini.py
├── .env                           # 環境変数（Gitignore）
├── .env.example                   # 環境変数テンプレート
├── .gitignore
├── requirements.txt               # Python依存関係
├── README.md
└── render.yaml                    # Renderデプロイ設定
```

### 6.2 依存関係（requirements.txt）

```txt
# Web Framework
fastapi==0.109.0
uvicorn[standard]==0.27.0
python-multipart==0.0.6

# AI/API
google-generativeai==0.3.2

# Web Scraping
beautifulsoup4==4.12.3
aiohttp==3.9.1
lxml==5.1.0

# Data Processing
pydantic==2.5.3
pydantic-settings==2.1.0

# Configuration
python-dotenv==1.0.0

# Security
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4

# Utils
jinja2==3.1.3
```

### 6.3 デプロイ設定（render.yaml）

```yaml
services:
  - type: web
    name: hair-salon-ai-template
    env: python
    region: singapore
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app.main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: GEMINI_API_KEY
        sync: false
      - key: SECRET_KEY
        generateValue: true
      - key: MAX_SCRAPING_PAGES
        value: 5
      - key: SCRAPING_DELAY
        value: 1.0
      - key: ADMIN_USERNAME
        value: admin
      - key: ADMIN_PASSWORD
        sync: false
```

---

## 7. 開発ガイドライン

### 7.1 コーディング規約

#### 7.1.1 Python
- **スタイル**: PEP 8準拠
- **型ヒント**: 必須（Python 3.10+の機能を活用）
- **ドキュメント**: Google Style Docstrings

```python
async def generate_templates(
    keyword: str,
    gender: str,
    season: str | None = None,
    count: int = 20
) -> list[dict]:
    """テンプレートを生成する
    
    Args:
        keyword: 検索キーワード
        gender: 性別（"ladies" or "mens"）
        season: 季節（オプション）
        count: 生成数
        
    Returns:
        生成されたテンプレートのリスト
        
    Raises:
        ScrapingError: スクレイピング失敗時
        GeminiAPIError: API呼び出し失敗時
    """
```

#### 7.1.2 JavaScript
- **スタイル**: Airbnb JavaScript Style Guide準拠
- **モダン構文**: ES6+（async/await、アロー関数等）
- **命名**: camelCase

```javascript
async function generateTemplates(formData) {
  try {
    const response = await fetch('/api/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(formData)
    });
    
    if (!response.ok) throw new Error('生成に失敗しました');
    
    return await response.json();
  } catch (error) {
    console.error('Error:', error);
    showErrorMessage(error.message);
  }
}
```

### 7.2 テスト方針

#### 7.2.1 単体テスト
- **フレームワーク**: pytest
- **カバレッジ目標**: 80%以上
- **対象**: 各サービスクラス、ユーティリティ関数

```python
# tests/test_scraper.py
import pytest
from app.core.scraper import scrape_titles

@pytest.mark.asyncio
async def test_scrape_titles_success():
    """正常系: タイトル取得成功"""
    titles = await scrape_titles("小顔", "ladies")
    assert len(titles) > 0
    assert all(isinstance(t, str) for t in titles)

@pytest.mark.asyncio
async def test_scrape_titles_no_results():
    """異常系: 該当なし"""
    titles = await scrape_titles("存在しないキーワード12345", "ladies")
    assert len(titles) == 0
```

#### 7.2.2 統合テスト
- **フレームワーク**: pytest + httpx
- **対象**: APIエンドポイント

```python
# tests/test_api.py
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_generate_templates():
    """テンプレート生成APIテスト"""
    response = client.post("/api/generate", json={
        "keyword": "小顔",
        "gender": "ladies",
        "season": "spring",
        "count": 5
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert len(data["data"]["templates"]) == 5
```

### 7.3 バージョン管理

#### 7.3.1 Git運用
- **ブランチ戦略**: GitHub Flow
  - `main`: 本番環境
  - `develop`: 開発環境
  - `feature/*`: 機能開発ブランチ

#### 7.3.2 コミットメッセージ
```
<type>: <subject>

<body>

<footer>
```

**Type一覧**
- `feat`: 新機能
- `fix`: バグ修正
- `docs`: ドキュメント
- `style`: コードスタイル
- `refactor`: リファクタリング
- `test`: テスト追加
- `chore`: その他

**例**
```
feat: 特集キーワード管理画面を追加

- CRUD操作の実装
- JSONファイルへの永続化
- バリデーション追加

Closes #123
```

---

## 8. 運用要件

### 8.1 監視

#### 8.1.1 ヘルスチェック
- **エンドポイント**: `GET /health`
- **レスポンス**:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-01-15T10:00:00Z"
}
```

#### 8.1.2 メトリクス
- リクエスト数
- レスポンスタイム
- エラー率
- スクレイピング成功率

### 8.2 バックアップ

#### 8.2.1 自動バックアップ
- **対象**: `data/features.json`
- **タイミング**: 更新時
- **保存先**: `data/backups/`
- **保持期間**: 30日

#### 8.2.2 手動バックアップ
- 定期的にGitリポジトリにコミット
- 重要な変更前に必ずバックアップ

### 8.3 トラブルシューティング

#### 8.3.1 よくある問題

**問題: スクレイピングが失敗する**
```
原因: HotPepper BeautyのHTML構造変更
対策: CSSセレクタを確認・更新
```

**問題: Gemini APIエラー**
```
原因: APIキー未設定 or 無効
対策: .envファイルを確認
```

**問題: 生成数が指定と異なる**
```
原因: JSON解析エラー
対策: プロンプトを見直し、出力形式を厳格化
```

---

## 9. 今後の拡張性

### 9.1 短期的な拡張（1-3ヶ月）
- [ ] お気に入り機能（ブラウザローカルストレージ使用）
- [ ] テンプレート評価機能（Good/Bad投票）
- [ ] エクスポート形式追加（Excel、Google Sheets連携）

### 9.2 中期的な拡張（3-6ヶ月）
- [ ] ユーザー認証・アカウント管理
- [ ] 生成履歴のデータベース保存
- [ ] A/Bテスト機能（複数パターン生成）
- [ ] 画像AI連携（スタイル画像の自動生成）

### 9.3 長期的な拡張（6ヶ月以降）
- [ ] マルチサロン対応
- [ ] 分析ダッシュボード（人気キーワード、トレンド分析）
- [ ] HotPepper Beauty自動投稿連携
- [ ] モバイルアプリ化

---

## 10. 付録

### 10.1 用語集

| 用語 | 説明 |
|------|------|
| テンプレート | タイトル、メニュー、コメント、ハッシュタグの4要素セット |
| 特集キーワード | Beauty Selectionに連動する特別なキーワード |
| スクレイピング | HotPepper Beautyからデータを自動収集する処理 |
| プロンプト | AIに指示を与えるテキスト |
| カード | テンプレート1件を表示するUIコンポーネント |

### 10.2 参考資料

- [FastAPI公式ドキュメント](https://fastapi.tiangolo.com/)
- [Google Gemini APIドキュメント](https://ai.google.dev/docs)
- [BeautifulSoup4ドキュメント](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Renderデプロイガイド](https://render.com/docs)

### 10.3 変更履歴

| バージョン | 日付 | 変更内容 |
|-----------|------|---------|
| 1.0 | 2025-01-15 | 初版作成 |

---

**文書管理**
- 作成日: 2025年1月15日
- 最終更新: 2025年1月15日
- 承認者: -
- 次回レビュー: 開発開始後1ヶ月