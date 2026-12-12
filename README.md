# 声ノート

手を動かしにくい生徒のための、声で文章と数式を書くノート。

- **声ノート（ログインなし）**：https://kei0518info-svg.github.io/koe-note/
  （このリポジトリの `index.html` を GitHub Pages で公開）
- **声ノート Claude版（Claudeでログイン）**：https://claude.ai/artifact/6Z5aCEipeNbAcby6uLY2g1
  （Claude のアーティファクト。slug は `claude_slug.txt`）

どちらも `src/` の同じプログラムから作ります。URL は変わらないので、更新すると生徒の画面にもそのまま反映されます。

## 更新のしかた（Claude との新しいチャットで）

1. ソース一式は Claude版アーティファクトのファイル `source/` に入っている（`source/src/*.js`, `source/src/index.html`,
   `source/webbuild.py` など）。Claude の read_file（slug は `claude_slug.txt`）で取り出して作業フォルダに置く。
   このリポジトリにも `webbuild.py`、`build.py`、`claude_url.txt`、`claude_slug.txt`、テストがある。
   KaTeX（`npm pack katex@0.16.11` を展開した `package/`）はテスト用に要る。
2. `src/` を直す。
   - `parser.js` 読み上げ→数式、`figure.js` 図形、`graph.js` グラフ、`app.js` ノートの編集、
     `extra.js` 保存・声の操作・写真と手書き、`claude.js` Claude版だけの部分（Claude に保存・AI）。
3. 組み立てる。
   - `python3 webbuild.py` → `dist/index_web.html`：これをリポジトリの `index.html` として上げる（GitHub Pages）。
   - `python3 webbuild.py claude` → `dist/claude/index.html`：同じ slug のアーティファクトに再公開する
     （publish_files に slug と base_version を付ける。新しく作らない）。
     Claude版の capabilities は `db`, `user`, `sample`, `downloads`。
4. テスト：`cd dist && python3 -m http.server 8765` を動かして `python3 t11.py`（ノート機能）、`python3 t12.py`（Claude版）。

## Claude版のしくみ

- ノートは Claude のアカウント（`data/users/<id>/`）に保存。写真は別の文書に分けて保存。
- 数式モードでは、まずふつうの読み取りで書き、AI（sample）の答えが来たら置きかえる。
- 「AI、…」で始めると、AI が声ノートの操作（tools）に直して実行する。「AIで直して」で数式を読み直す。
- 生徒（組織の外のアカウント）が保存できるように、共有では「編集者」として招待する。
