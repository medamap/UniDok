# 10. Package Manager Format (外部パッケージの依存関係)

Unity プロジェクトに外部パッケージ（今回は例として `NuGetForUnity`）を導入した際の、YAML（JSON）レベルでの変化を解析しました。

Unity プロジェクトの核となる「依存関係の管理」は、主に `Packages/manifest.json` という単一の JSON ファイルに集約されています。

## 1. `Packages/manifest.json` の変化
パッケージマネージャ経由で新しいパッケージ（特に Git URL 経由など）をインストールすると、`manifest.json` の `dependencies` オブジェクトに一行追加されます。

```json
{
  "dependencies": {
    "com.github-glitchenzo.nugetforunity": "https://github.com/GlitchEnzo/NuGetForUnity.git?path=/src/NuGetForUnity",
    "com.unity.ai.navigation": "2.0.10",
    // ... [既存のビルトインパッケージ群] ...
  }
}
```

### パッケージの指定形式
追加されるパッケージの記述には、主に以下のパターンがあります。
1. **Unity Registry (公式)**: `"com.unity.xxx": "1.0.0"` のようにバージョン番号のみを指定。
2. **Git URL**: `"com.author.package": "https://github.com/..."` のようにリポジトリのURL（必要なら `#ブランチ名` や `?path=サブフォルダ`）を指定。
3. **ローカルパス**: `"com.author.package": "file:../../MyLocalPackage"` のようにローカルの別フォルダを指定。

## 2. バージョン固定 (`Packages/packages-lock.json`)
Unity 2019以降は、npm と同様に `packages-lock.json` が生成され、インストールされたパッケージの厳密なバージョン（または Git のコミットハッシュ）がロックされます。

例えば、Git URL 経由でパッケージ（例: `com.cysharp.r3`）をインストールした場合、以下のように**コミットのハッシュ値**が書き込まれ、複数人での開発環境を完全に一致させる仕組みが働きます。

```json
    "com.cysharp.r3": {
      "version": "https://github.com/Cysharp/R3.git?path=src/R3.Unity/Assets/R3.Unity",
      "depth": 0,
      "source": "git",
      "dependencies": {
        "com.unity.modules.imgui": "1.0.0"
      },
      "hash": "dc69078430149db8cd93069f502cefe148745b4b" // ← ここでコミットが固定される
    }
```
CI/CD 環境や自動生成する際には、この `packages-lock.json` もバージョン管理に含めることで、常に同じバージョンが復元されます。

## 3. 派生して生成されるファイル群 (NuGetForUnity 等の特殊パッケージの場合)
`NuGetForUnity` などの一部の「初期化スクリプト内包アセット」を導入した場合は、Unity エンジン側の再コンパイルが走った後、アドオン特有の初期化設定ファイル群（`Assets/NuGet.config` など）が自動生成されることがあります。
しかし通常の純粋な UPM パッケージ（今回の `R3` など）の場合は、`Assets/` 以下を汚染することなく `Packages/` フォルダ内（実態はグローバルキャッシュから参照される）だけで完全に完結します。

## 結論とオートメーションへの教訓
AIや自動生成スクリプトが「特定のSDK（VRChatSDKなど）やパッケージに依存したプロジェクト」を構築するためのルールは、非常にシンプルです。

**👉 `Packages/manifest.json` に、必要な依存関係（URLやバージョン）を一行テキスト追記するだけ！**

プロジェクトを開く前にこの JSON を書き換えておけば、Unity エディタが起動した直後（またはバッチモード実行時）に「パッケージの解決・ダウンロード・ソースコードの展開・アセンブリの再コンパイル」までの全プロセスを**自動で進行**してくれます。

自動生成ツールは、外部ライブラリの `DLL` や `ソースコード` を直接自力で配置する必要はありません。全て `manifest.json` への追記（宣言的パッケージ管理）で完結します。

### UPM では解決できない依存関係 (NuGetForUnity)
R3 や VContainer のように、純粋な C# 標準ライブラリ（`Microsoft.Bcl.AsyncInterfaces` や `System.Threading.Channels` 等）の `.dll` を要求するパッケージは、UPM 単独では解決できません。
その場合は **NuGetForUnity** を導入し、別途プロジェクト直下の `Assets/packages.config` に依存を記述します。
```xml
<?xml version="1.0" encoding="utf-8"?>
<packages>
  <package id="System.Threading.Channels" version="8.0.0" manuallyInstalled="true" />
  <package id="Microsoft.Bcl.TimeProvider" version="8.0.0" manuallyInstalled="true" />
  <package id="R3" version="1.3.0" manuallyInstalled="true" />
</packages>
```
これにより、自動的に `Assets/Packages/` に DLL がダウンロードされ、Unity 側で管理可能になります。

#### CLI による NuGet バックグラウンド復元 (外部ストレージ対応)
コマンドライン（ヘッドレスモード）からの自動化において、Unityが標準パスではなく外部ストレージ等にインストールされている場合、Unity Hub の設定ファイルからパスを動的に取得できます。

- **Mac:** `~/Library/Application Support/UnityHub/secondaryInstallPath.json`
- **Windows:** `%APPDATA%\UnityHub\secondaryInstallPath.json`

ここからベースパス（例: `/Volumes/PoppoSSD2T/Application/Unity`）を取得し、`ProjectSettings/ProjectVersion.txt` に記載されたバージョン（例: `6000.3.10f1`）と結合することで、実行ファイルのフルパスが導き出せます。

実行可能パスが判明すれば、以下のコマンドで Unity GUI を開くことなく `NuGetForUnity` のパッケージ復元を CLI からキックできます。
```bash
<Unity Executable Path> -batchmode -nographics -quit -projectPath "<Project Path>" -executeMethod HeadlessBuilder.RestorePackages
```
※注意: 既に Unity Editor でそのプロジェクトが開かれている場合は、プロセスロックがかかりこのコマンドはエラーになります。

#### ⚠️ `PackageRestorer.Restore` は `-executeMethod` で直接呼べない
NuGetForUnity の `PackageRestorer.Restore(bool slimRestore)` メソッドはパラメータを要求するため、Unity の `-executeMethod` フラグ（引数ゼロのメソッドのみ対応）では直接呼び出し**不可**です。

また、`NugetForUnity` アセンブリは Editor 専用アセンブリ（`asmdef` の `includePlatforms: ["Editor"]`）であるため、他の Editor スクリプトから `using NugetForUnity` と直接参照すると、アセンブリ解決の順序問題でコンパイルエラーが発生します。

**解決策: `HeadlessBuilder.cs` ラッパーをリフレクション経由で実装する**

`Assets/Editor/HeadlessBuilder.cs` として配置し、ランタイムリフレクションで `NugetForUnity` アセンブリを検索・呼び出します。

```csharp
using UnityEngine;
using System.Reflection;
using System;

public static class HeadlessBuilder
{
    public static void RestorePackages()
    {
        try
        {
            var assembly = Assembly.Load("NuGetForUnity");
            var type = assembly.GetType("NugetForUnity.PackageRestorer");
            var method = type.GetMethod("Restore", BindingFlags.Static | BindingFlags.Public);
            method.Invoke(null, new object[] { false });
            Debug.Log("NuGetForUnity restore executed successfully via reflection.");
        }
        catch (Exception e)
        {
            Debug.LogError("Failed to execute NuGetForUnity restore: " + e.Message);
        }
    }
}
```

### UPM + NuGet の2段階インストール手順（MessagePack 等）
一部のパッケージ（例: **MessagePack**）は「UPM パッケージ（Unity ラッパー）」と「NuGet パッケージ（コア DLL）」の2つが揃って初めてコンパイルが通ります。
この場合、**UPM パッケージを先に入れてしまうと、DLL がなくてコンパイルエラーが発生し、CLI の `-executeMethod` 実行前に Unity が強制終了**してしまいます。

**正しいインストール順序:**

```
① packages.config に NuGet 側 (MessagePack.dll 等) を追記
② manifest.json から UPM 側 (Unity ラッパー) を一時的に外す（または後回し）
③ HeadlessBuilder を使って NuGet DLL を先にダウンロード
   → <Unity Executable Path> -batchmode -nographics -quit -projectPath "<Project Path>" -executeMethod HeadlessBuilder.RestorePackages
④ manifest.json に UPM 側を戻す
⑤ 最後に batchmode で全コンパイル検証 (Exit code: 0 を確認)
   → <Unity Executable Path> -batchmode -nographics -quit -projectPath "<Project Path>"
```

### manifest.json のキー名（パッケージ名）の調べ方
`manifest.json` に記載するキー名は、パッケージの `package.json` 内の `"name"` フィールドと**完全に一致**しなければなりません。
GitHub URL からは推測が難しい場合があります（例: `com.cysharp.r3` ではなく `com.github.messagepack-csharp` など）。

**調べ方:**
1. 一度間違ったキー名で登録すると、Unity が「キー名と package.json の name が不一致」というエラーを出し、**正しい name を教えてくれる**。
2. GitHub でリポジトリ内の `package.json` を直接確認する。

### 実験で判明した主要パッケージの依存 DLL 一覧
| パッケージ | 種別 | 必要な NuGet DLL |
|---|---|---|
| **R3** (Cysharp) | UPM (OpenUPM `com.cysharp.r3`) + NuGet | `R3.dll`, `Microsoft.Bcl.TimeProvider.dll`, `Microsoft.Bcl.AsyncInterfaces.dll`, `System.Threading.Channels.dll` |
| **VContainer** | UPM (Git URL) のみ | なし（完全自己完結） |
| **UniTask** | UPM (Git URL) のみ | なし（完全自己完結） |
| **MessagePack** | UPM (Git URL `com.github.messagepack-csharp`) + NuGet | `MessagePack.dll`, `MessagePack.Annotations.dll`, `System.Collections.Immutable.dll`, `Microsoft.NET.StringTools.dll` |
| **MessagePipe** | UPM (Git URL) のみ・複数パッケージ | なし（完全自己完結） |

> [!CAUTION]
> **NuGet 依存エラーのコンパイル後発パターン**
>
> `System.Collections.Immutable` などの BCL 依存 DLL が不足している場合、C# コンパイラは **エラーを出さず、Exit code: 0 で終了する**ことがあります。
> しかし Unity が DLL をロードするフェーズ（アセンブリ解決フェーズ）で初めて以下のようなログが出て実際には機能しません：
> ```
> Assembly 'Assets/Packages/MessagePack.3.1.4/lib/.../MessagePack.dll' will not be loaded due to errors:
> Unable to resolve reference 'System.Collections.Immutable'. Is the assembly missing or incompatible with the current platform?
> ```
> **対処法**: このログが出た場合、エラーメッセージ中の参照名を NuGet パッケージ名として追加し、`HeadlessBuilder.RestorePackages` で再ダウンロードします。


### 分割された UPM パッケージ構成（MessagePipe パターン）
MessagePipe のように、1つのライブラリが「コア」と「DI コンテナ統合」に分割して UPM パッケージとして配布される場合があります。
この場合、**コアと統合パッケージを同時に `manifest.json` に追記するだけ**で、NuGet は一切不要です。

```json
{
  "dependencies": {
    "com.cysharp.messagepipe": "https://github.com/Cysharp/MessagePipe.git?path=src/MessagePipe.Unity/Assets/Plugins/MessagePipe",
    "com.cysharp.messagepipe.vcontainer": "https://github.com/Cysharp/MessagePipe.git?path=src/MessagePipe.Unity/Assets/Plugins/MessagePipe.VContainer"
  }
}
```

**依存関係の前提条件 (MessagePipe の場合):**
- `com.cysharp.unitask` — UniTask が必要（`ValueTask` の代替として使用）
- `jp.hadashikick.vcontainer` — VContainer 統合パッケージを使用する場合のみ必要

**DI コンテナ統合パッケージの選択肢:**
| 統合パッケージ | `manifest.json` のキー名 | 前提 DI コンテナ |
|---|---|---|
| MessagePipe.VContainer | `com.cysharp.messagepipe.vcontainer` | VContainer |
| MessagePipe.Zenject | `com.cysharp.messagepipe.zenject` | Zenject (Extenject) |
| （統合なし） | コアのみでも動作可能 | BuiltinContainerBuilder |

**Unity 固有の制限事項 (IL2CPP 対応):**
Unity では IL2CPP ビルド時のオープンジェネリクス制約により、**全ての型を手動で登録する必要があります**（.NET 標準の自動登録は使用不可）。
