# TextMeshPro Essential Resources の初期化（CLI 自動化）

## 目的
Unity の TMP (TextMeshPro) Essential Resources を CLI（-batchmode）から自動インポートする方法を調査する。
「Window > TextMeshPro > Import TMP Essential Resources」相当の処理を完全自動化できるかを確認する。

> **参照ドキュメント**: 本シチュエーション調査で新規判明（実験済み）

## 調査結果サマリー

### ✅ `AssetDatabase.ImportPackage()` 自体は batchmode で呼べる
### ❌ しかし、ファイルはディスクに書き出されない（！）

```
ログ: "[HeadlessBuilder] TMP Essential Resources imported successfully."
ログ: "Imports: total=0 (actual=0, local cache=0, cache server=0)"
```

`AssetDatabase.ImportPackage(path, false)` を batchmode から呼び出すと、エラーなく完了するが、
`Imports: total=0` と記録され、`Assets/TextMesh Pro/` フォルダは生成されない。
**batchmode では AssetDatabase のファイル書き出しが機能しない**ことが実験で判明。

## 自動化の対応方針（確定版）

### ✅ 推奨A：`.unitypackage` を tar で直接展開する方式

`.unitypackage` は **gzip tar アーカイブ** 形式。GUID フォルダ + `pathname` ファイルで配置先を決定できる。
Python スクリプトで展開・再構築が可能。

### ✅ 推奨B：参照プロジェクトからのフォルダコピー方式
手動インポート済みの `Assets/TextMesh Pro/` フォルダを保管し、新規プロジェクト時にコピーする。

## 期待される差分 (または検証ポイント)
- [x] `AssetDatabase.ImportPackage()` は batchmode で `Imports: total=0` を返しファイルを生成しないことを確認
- [x] `.unitypackage` は gzip tar であり tar で展開可能なことを確認
- [x] `secondaryInstallPath.json` から外部SSDのインストールパスを動的取得できることを確認
- [x] Python tar 展開方式で **37ファイル** が正しいパスに配置されることを実験で確認 ✅
