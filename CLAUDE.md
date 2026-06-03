# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 起動・開発コマンド

```bash
# アプリ起動
streamlit run app.py

# 依存パッケージのインストール
pip install -r requirements.txt

# 構文チェック
python -m py_compile app.py
```

## API キー設定

`.env` ファイルを作成して `GEMINI_API_KEY` を設定する（`.env.example` を参照）。
`.env` が存在しない場合は、アプリのサイドバーから実行時に入力できる。

## アーキテクチャ

`app.py` 一ファイル構成。以下の4層に分かれている。

### 1. Gemini クライアント層
- `get_api_key()` — `.env` → `st.session_state` の優先順でキーを解決
- `stream_response(prompt, temperature)` — `google-genai` の `generate_content_stream` を使いジェネレータを返す
- モデルは `gemini-2.0-flash` 固定

### 2. サイドバーナビゲーション
- `TOOLS` dict（表示ラベル → ツールID）がナビゲーションの唯一の定義
- `st.radio` で選択されたラベルを ID に変換し、末尾の `pages[tool]()` でページ関数を呼ぶ

### 3. 共通ヘルパー
- `generate_button(label)` — プライマリボタンを全幅で返す
- `show_output(prompt, temperature)` — API 可否チェック → スピナー → `st.write_stream` でストリーミング表示

### 4. ページ関数（各ツール）
`page_blog`, `page_email`, `page_summarize`, `page_expert`, `page_sns`, `page_proofread`, `page_copy`, `page_minutes` の8関数。
いずれも同じパターン：入力 UI 構築 → ボタン押下でプロンプト組み立て → `show_output()` 呼び出し。

## 新しいツールの追加手順

1. `page_xxx()` 関数を追加する
2. `TOOLS` dict にエントリを追加する（`"絵文字 ラベル": "xxx"`）
3. `pages` dict に `"xxx": page_xxx` を追加する

## 依存パッケージ

| パッケージ | 用途 |
|---|---|
| `streamlit` | UI フレームワーク |
| `google-genai` | Gemini API クライアント（`google-generativeai` は非推奨のため使わない） |
| `python-dotenv` | `.env` ファイル読み込み |

## temperature の使い分け

各ツールの `temperature` は用途に応じて設定済み。変更する際の目安：
- 事実重視・校正系: `0.3〜0.5`
- ビジネス文書系: `0.5〜0.7`
- クリエイティブ系: `0.75〜0.9`
