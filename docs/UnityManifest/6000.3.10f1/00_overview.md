# Unity 6000.3.10f1: 初期プロジェクト構造の概要

プロジェクト作成時の基本パラメータは以下のように設定して生成した環境をベースとする。

- **Unity Version**: 6000.3.10f1
- **Template**: Universal 3D
- **Project Name**: SandBox
- **Organization**: Megamin Studio

## 1. ベースのディレクトリ構造
初期状態の `SandBox/` ディレクトリ配下は以下のようになっている。

```text
├── .vscode/               (VSCode関連設定・存在する場合)
├── Assembly-CSharp-Editor.csproj
├── Assembly-CSharp.csproj
├── Assets/                (ユーザーがアセットを配置する主要なディレクトリ)
├── Library/               (Unityエディタが生成するキャッシュ・ビルドデータ)
├── Logs/                  (エディタのログ出力先)
├── Packages/              (マニフェスト等、パッケージ管理用。実体は一部除きローカルキャッシュ依存)
├── ProjectSettings/       (プロジェクト全体の設定ファイル群。Git管理必須)
├── SandBox.slnx
├── Temp/                  (一時ファイル。Git管理不要)
└── UserSettings/          (ユーザー固有のエディタ設定。通常Gitでは無視だがレイアウト等が含まれる)
```

## 2. Organization についての注意
Unity Hubで「Organization: Megamin Studio」としてプロジェクトを立ち上げた場合、**プレーンテキストとして「Megamin Studio」という文字列が `ProjectSettings` 配下のYAMLファイル等に記録されるわけではない** ことが判明した。（Unity Dashboard上の連携に用いられる内部IDと紐づいている可能性が高い）。

実際の `companyName`（Edit > Project Settings > Player で表示される「Company Name」）は `DefaultCompany` になっている。必要に応じて、後からスクリプト（または手動）で書き換えることで初めてYAMLに反映される。
