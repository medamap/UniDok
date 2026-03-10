# TextMeshPro Essential Resources の初期化（CLI 自動化）

## 目的
Unity の TMP (TextMeshPro) Essential Resources を CLI（-batchmode）から自動インポートする方法を調査する。
「Window > TextMeshPro > Import TMP Essential Resources」相当の処理を完全自動化できるかを確認する。

> **参照ドキュメント**: 本シチュエーション調査で新規判明（実験済み）

## 前提条件
- `com.unity.ugui` が `manifest.json` に存在すること
- Unity Editor インストール済みであること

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

---

## 自動化の対応方針（確定版）

### ✅ 推奨A：`.unitypackage` を tar で直接展開する方式

`.unitypackage` は内部が **gzip tar アーカイブ** 形式であり、各アセットは GUID 名のフォルダに格納されている。
Python スクリプトで展開・再構築が可能。

#### .unitypackage の内部構造
```
TMP Essential Resources.unitypackage (gzip tar)
├── {guid1}/
│   ├── asset         ← 実際のファイル内容
│   ├── asset.meta    ← .meta ファイル内容
│   └── pathname      ← "Assets/TextMesh Pro/Fonts/LiberationSans.ttf" 等の配置先パス
├── {guid2}/
│   └── ...
```

#### 展開スクリプト（Python）
```python
import tarfile, os, shutil

def extract_unitypackage(pkg_path, output_dir):
    with tarfile.open(pkg_path, "r:gz") as tar:
        tar.extractall("/tmp/tmp_unitypackage")

    for guid_dir in os.listdir("/tmp/tmp_unitypackage"):
        full_dir = os.path.join("/tmp/tmp_unitypackage", guid_dir)
        pathname_file = os.path.join(full_dir, "pathname")
        if not os.path.exists(pathname_file):
            continue
        with open(pathname_file) as f:
            dest_path = f.read().strip()
        dest = os.path.join(output_dir, dest_path)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        asset = os.path.join(full_dir, "asset")
        meta  = os.path.join(full_dir, "asset.meta")
        if os.path.exists(asset):
            shutil.copy2(asset, dest)
        if os.path.exists(meta):
            shutil.copy2(meta, dest + ".meta")

# 使用例
project_path = "/path/to/SandBox"
pkg_path = "/Volumes/.../com.unity.ugui/Package Resources/TMP Essential Resources.unitypackage"
extract_unitypackage(pkg_path, project_path)
```

### ✅ 推奨B：参照プロジェクトからのフォルダコピー方式
手動インポート済みの `Assets/TextMesh Pro/` フォルダを zip 等で保管し、
新規プロジェクト時にそのままコピーする。

---

## `.unitypackage` の場所（実験で確認）

| ケース | パス |
|---|---|
| 外部SSD（secondaryInstallPath.json 参照） | `{secondaryPath}/{version}/Unity.app/Contents/Resources/PackageManager/BuiltInPackages/com.unity.ugui/Package Resources/TMP Essential Resources.unitypackage` |
| 標準 /Applications | `/Applications/Unity/Hub/Editor/{version}/Unity.app/Contents/Resources/PackageManager/BuiltInPackages/com.unity.ugui/Package Resources/TMP Essential Resources.unitypackage` |

パスは `ProjectSettings/ProjectVersion.txt` の `m_EditorVersion` と `secondaryInstallPath.json` から動的に生成できる。

## 期待される差分 (または検証ポイント)
- [x] `AssetDatabase.ImportPackage()` は batchmode で `Imports: total=0` を返しファイルを生成しないことを確認
- [x] `.unitypackage` は gzip tar であり tar で展開可能なことを確認
- [x] `secondaryInstallPath.json` から外部SSDのインストールパスを動的取得できることを確認
- [x] Python tar 展開方式で **37ファイル** が正しいパスに配置されることを実験で確認 ✅
