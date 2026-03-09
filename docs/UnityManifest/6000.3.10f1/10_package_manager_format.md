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
