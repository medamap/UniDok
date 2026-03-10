# TextMeshPro Essential Resources の CLI 自動化

## 概要

TMP Essential Resources の自動化について、バッチモードでの実験を通じて判明した重要な制約と代替手法をまとめる。

---

## 実験結果

### 試したこと
`HeadlessBuilder.cs` に以下のメソッドを追加し、Unity batchmode から呼び出した:

```csharp
AssetDatabase.ImportPackage(packagePath, false); // false = ダイアログなし
```

### 結果：サイレント失敗

```
[HeadlessBuilder] TMP Essential Resources imported successfully.  ← ログは成功
Imports: total=0 (actual=0, local cache=0, cache server=0)       ← 実際は何もインポートされていない
```

**`AssetDatabase.ImportPackage()` は batchmode/nographics モードでは AssetDatabase への書き出しを行わない**。
エラーも発生せずに「成功」と見せかけるため、ログだけを見ると気づきにくい。

---

## .unitypackage の場所

| 環境 | パス |
|---|---|
| 外部SSD（secondaryInstallPath.json） | `{secondaryPath}/{version}/Unity.app/Contents/Resources/PackageManager/BuiltInPackages/com.unity.ugui/Package Resources/TMP Essential Resources.unitypackage` |
| 標準 /Applications | `/Applications/Unity/Hub/Editor/{version}/Unity.app/Contents/Resources/PackageManager/BuiltInPackages/com.unity.ugui/Package Resources/TMP Essential Resources.unitypackage` |

Unity バージョンは `ProjectSettings/ProjectVersion.txt` の `m_EditorVersion` から動的取得。  
外部SSDパスは `~/Library/Application Support/UnityHub/secondaryInstallPath.json` から取得。

---

## 正しい自動化方針

### 方針 A：unitypackage を tar で展開する（完全自動化）

`.unitypackage` は **gzip tar アーカイブ**。内部構造:

```
{guid}/
├── asset        ← ファイル本体
├── asset.meta   ← .meta ファイル
└── pathname     ← 配置先パス（例: "Assets/TextMesh Pro/Fonts/LiberationSans.ttf"）
```

Python スクリプトでの展開:

```python
import tarfile, os, shutil

def extract_unitypackage(pkg_path, project_path):
    extract_tmp = "/tmp/tmp_unitypackage"
    with tarfile.open(pkg_path, "r:gz") as tar:
        tar.extractall(extract_tmp)

    for guid_dir in os.listdir(extract_tmp):
        full_dir = os.path.join(extract_tmp, guid_dir)
        pathname_file = os.path.join(full_dir, "pathname")
        if not os.path.exists(pathname_file):
            continue
        with open(pathname_file) as f:
            dest_rel = f.read().strip()
        dest = os.path.join(project_path, dest_rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        asset = os.path.join(full_dir, "asset")
        meta  = os.path.join(full_dir, "asset.meta")
        if os.path.exists(asset):
            shutil.copy2(asset, dest)
        if os.path.exists(meta):
            shutil.copy2(meta, dest + ".meta")
```

### 方針 B：参照プロジェクトからのコピー（シンプル）

いったん手動インポートした `Assets/TextMesh Pro/` フォルダを保存し、新規プロジェクト構築時にコピーする。
CI/CD パイプライン上ではこちらが安定。

---

## `HeadlessBuilder.cs` への影響

現在の `ImportTMPEssentials()` は **動作の検証用** として残しておくが、
実際の自動化フローでは上記の Python 展開スクリプトを採用する。

```csharp
// ⚠️ batchmode では Imports: total=0 になる（ファイルが生成されない）
// 参考用として残す
public static void ImportTMPEssentials() { ... }
```
