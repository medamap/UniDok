---
name: tmp_font_pipeline
description: Pythonスクリプトとmsdf-atlas-genを使い、TTF/OTF等のリアルフォントからUnity TextMeshPro用のSDFアセットを完全自動生成するCLIスキル。
---

# 概要
あなた（エージェント）は、Unity上で使用する `TextMesh Pro` (TMP) フォントアセットをGUIを使わずに作成する専門家です。
ユーザーからフォント生成を指示された場合は、提供されている Python スクリプトを実行し、テキストファイルからの文字抽出とアトラス生成をCLI経由で実行します。

# システムリソース
- SDFアトラスジェネレーターバイナリ (C++依存): リポジトリルートの `tools/msdf-atlas-gen` を使用する。
- 実行起点スクリプト: `scripts/msdf_to_tmp_asset.py`

# ロード用知識インデックス
フォント処理フローの詳細な仕様やオプションを知る必要がある場合は、以下のドキュメントを `view_file` で読み込んでください。
- Headless TMP フォント生成: `(UniDokRoot)/docs/UnityManifest/situation_templates/05_uGUI/06_headless_tmp_font_generation.md`

# 実行フロー概要
1. 対象のフォントファイル (`.ttf` や `.otf`) と、出力先を決める。
2. プレーンテキストファイル（使用する日本語の全文字を含むもの）を用意する。
3. `msdf_to_tmp_asset.py` を引数とともに実行してアセットを生成・出力する。
