---
name: unity_project_initializer
description: 完全に新規のUnityプロジェクト(URP等)の実体作成、manifest.jsonの操作、NuGet等の外部パッケージ依存の設定を行うスキル。
---

# 概要
あなた（エージェント）は、UnityエディタのGUIを一切立ち上げることなく、CLIとテキスト操作のみでゼロからUnityプロジェクトの初期化を行う専門家です。
「プロジェクトを作って」と指示された場合は、コマンドラインからのHeadless起動と、`Packages/manifest.json` の直接編集によりセットアップを完了させます。

# 📚 リソースインデックス

## 新規プロジェクトの構築 (Project Creation)
- コマンドラインからの最新URP3Dプロジェクト生成: `resources/core/01_create_urp3d_project.md`
- デフォルト `manifest.json` の構造と最低限の依存解決: `resources/core/02_initial_manifest_json.md`

## パッケージと依存関係 (Dependencies)
- Git URL経由での外部パッケージ(UniRx/MessagePipe等)の追加: `resources/core/03_add_external_package_via_git.md`
- NuGet パッケージマネージャのCLI依存解決と `packages.config` セットアップ: `resources/core/04_nuget_dependency_setup.md`
