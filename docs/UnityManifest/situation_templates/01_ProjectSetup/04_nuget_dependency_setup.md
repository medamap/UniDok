# NuGet 依存パッケージを packages.config 経由でセットアップする

## 目的
UPM だけでは解決できない NuGet 由来の DLL（BCL 系など）を `packages.config` + NuGetForUnity で
インストールする手順と、デッドロック回避のための正しいインストール順序を確認する。

> **参照ドキュメント**: `10_package_manager_format.md`, `11_package_install_strategy.md`

## 前提条件
- Unity プロジェクトが作成済みであること
- NuGet DLL を要求するパッケージを追加しようとしていること（例: R3, MessagePack）

## 手順 (R3 を追加する場合の例)
- [ ] **Step 1**: `manifest.json` に NuGetForUnity を追加する（R3 の UPM ラッパーはまだ追加しない）:
  ```json
  "com.github-glitchenzo.nugetforunity": "https://github.com/GlitchEnzo/NuGetForUnity.git?path=/src/NuGetForUnity"
  ```
- [ ] **Step 2**: `Assets/Editor/HeadlessBuilder.cs` が存在しない場合は配置する（リフレクション経由で NuGet 復元を呼び出すラッパー）
- [ ] **Step 3**: `Assets/packages.config` に NuGet 依存を記述する:
  ```xml
  <?xml version="1.0" encoding="utf-8"?>
  <packages>
    <package id="R3" version="1.3.0" manuallyInstalled="true" />
    <package id="Microsoft.Bcl.TimeProvider" version="8.0.0" manuallyInstalled="true" />
    <package id="Microsoft.Bcl.AsyncInterfaces" version="6.0.0" manuallyInstalled="true" />
    <package id="System.Threading.Channels" version="8.0.0" manuallyInstalled="true" />
  </packages>
  ```
- [ ] **Step 4**: CLI でヘッドレスモードで NuGet 復元を実行する:
  ```bash
  <Unity Executable> -batchmode -nographics -quit -projectPath "<ProjectPath>" -executeMethod HeadlessBuilder.RestorePackages
  ```
- [ ] **Step 5**: `manifest.json` に R3 の UPM ラッパーを追記し、最終ビルド確認:
  ```bash
  <Unity Executable> -batchmode -nographics -quit -projectPath "<ProjectPath>"
  # Exit code: 0 を確認
  ```
- [ ] **Step 6**: `will not be loaded` エラーが残っていないかログで確認する:
  ```bash
  grep "will not be loaded" ~/Library/Logs/Unity/Editor.log | tail -20
  ```

## 期待される差分 (または検証ポイント)
- [ ] `Assets/packages.config` が XML 形式で生成されること
- [ ] NuGet 復元後に `Assets/Packages/` に DLL が展開されること
- [ ] UPM ラッパーを先に入れると DLL 不足でビルドが失敗するため、Step 4 → Step 5 の順序が必須であること

## ⚠️ 注意事項
- `PackageRestorer.Restore(bool)` はパラメータを持つため `-executeMethod` では直接呼べない → HeadlessBuilder 経由が必要
- Unity がすでに起動中の場合は CLI コマンドはプロセスロックでエラーになる
