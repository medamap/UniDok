# Unity Manifest Analysis

このディレクトリは、Unityの各バージョンにおけるプロジェクト構造、生成ファイル（YAML/JSON/その他）、メタデータの仕様を解析し、蓄積していくためのナレッジベースです。

将来的にバージョンを跨いだ比較や、別バージョンへの移行・自動化をスムーズに行うため、各バージョンディレクトリ配下の**マークダウンファイル名は完全に統一**します。

## ディレクトリ構造

```text
UnityManifest/
├── README.md               # このファイル。全体のルールとファイル名の定義
├── 6000.3.10f1/            # Unity 6.3 LTS の解析データ
│   ├── 00_overview.md      # そのバージョン特有の変更点、概要
│   ├── 01_project_settings.md # Edit > Project Settings 関連のファイル群 (.asset)
│   ├── 02_scene_format.md  # シーンファイル (.unity) のYAML構造
│   ├── 03_prefab_format.md # プレハブファイル (.prefab) のYAML構造
│   ├── 04_meta_files.md    # アセットのメタファイル (.meta) の構造とGUID管理
│   ├── 05_materials.md     # マテリアル (.mat) の構成
│   ├── 06_packages.md      # Packages/manifest.json 等のパッケージ管理構造
│   └── 07_build_settings.md # ビルド設定に関連するファイル群
└── {other_versions}/       # 他のバージョンの解析データ (ファイル構成は上記と完全一致させる)
```

## 解析の進め方ルール
1. **差分駆動**: 新しい要素を追加・変更した際は、必ず直前のGitコミット（またはバックアップ）とのDiffを取り、どのIDやプロパティが変動したかを記録する。
2. **フォーマットの共通化**: 各マークダウンファイル内での記載フォーマットも可能な限り統一し、パースや機械学習（CodexやLLMでの読み込み）がしやすい状態を保つ。
