# 01. Project Settings の初期状態

`ProjectSettings/` フォルダ配下の設定ファイルに関する解析。

## ProjectSettings.asset の概要
`ProjectSettings/ProjectSettings.asset` はプロジェクトのグローバルなプロパティ（Player Settings など）を保持する。

基本書式（YAML）は以下の通り。
```yaml
%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!129 &1
PlayerSettings:
  ...
```

### 主要なメタデータの記録場所

初期作成直後の状態で、以下のキーが存在する。

- `productName: SandBox`
  - ユーザーがHubで指定した「Project Name」。ここに格納される。
- `companyName: DefaultCompany`
  - Organization を Unity Hub で指定しても、PlayerSettingsのデフォルトカンパニー名は `DefaultCompany` になる。

### Unity テンプレート・依存パッケージの記録

Universal 3D テンプレートから作成されたことを示すログがある。
```yaml
  templatePackageId: com.unity.template.urp-blank@17.1.0
  templateDefaultScene: Assets/Scenes/SampleScene.unity
```
このメタデータによって、どのテンプレートをベースに作られたかが記録されている。
