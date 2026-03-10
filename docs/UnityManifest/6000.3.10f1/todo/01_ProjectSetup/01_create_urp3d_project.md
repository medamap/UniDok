# 新規プロジェクトを作成する (Universal 3D テンプレート)

## 目的
Unity Hub から「Universal 3D」テンプレートで新規プロジェクトを作成した時の初期ディレクトリ構造と、
`ProjectSettings/ProjectSettings.asset` に記録される主要なメタデータを確認する。

> **参照ドキュメント**: `00_overview.md`, `01_project_settings.md`

## 前提条件
- Unity 6000.3.10f1 がインストールされていること
- Unity Hub が使用可能なこと

## 手順
- [ ] Unity Hub から「新規プロジェクト」を作成する（テンプレート: Universal 3D）
- [ ] プロジェクト名: `SandBox`、Organization: `Megamin Studio` を指定
- [ ] 作成後、以下のディレクトリ構造が生成されているかを確認する:
  - `Assets/`, `Library/`, `Logs/`, `Packages/`, `ProjectSettings/`, `Temp/`, `UserSettings/`
  - ルートに `Assembly-CSharp.csproj`, `Assembly-CSharp-Editor.csproj`, `*.slnx` が生成されていること
- [ ] `ProjectSettings/ProjectSettings.asset` を YAML として開き、以下を確認する:
  - `productName: SandBox` (プロジェクト名が記録されていること)
  - `companyName: DefaultCompany` (Organization は反映されず DefaultCompany になることに注意)
  - `templatePackageId: com.unity.template.urp-blank@17.1.0` (使用テンプレートの記録)
  - `templateDefaultScene: Assets/Scenes/SampleScene.unity`

## 期待される差分 (または検証ポイント)
- [ ] `ProjectSettings/ProjectSettings.asset` が YAML 形式 (`%YAML 1.1`, `!u!129`) で生成される
- [ ] `companyName` が `DefaultCompany` になっていること（Organization 名は入らない）
- [ ] `templatePackageId` にテンプレート識別子が記録されていること
