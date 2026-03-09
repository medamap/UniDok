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

## 2. 派生して生成されるファイル群 (NuGet パッケージの場合)
今回は `NuGetForUnity` という「Unity内でNuGetパッケージを扱うための拡張アセット」を導入したため、Unity エンジン側の再コンパイルが走り、さらにアドオン特有の初期化設定ファイル群が `Assets/` に自動生成されました。

- **`Assets/NuGet.config`**: NuGet の取得元サーバーやインストール先（`./Packages`）などを定義したXMLファイル。
- **`Assets/packages.config`**: 実際にインストールした NuGet パッケージの一覧を記録するXMLファイル（まだ空）。

※ 通常の純粋な Unity パッケージの場合は、`Packages/manifest.json` と、そのバージョン固定情報を記録する `Packages/packages-lock.json`（存在する場合）が書き換わるのみです。

## 結論とオートメーションへの教訓
AIや自動生成スクリプトが「特定のSDK（VRChatSDKなど）やパッケージに依存したプロジェクト」を構築するためのルールは、非常にシンプルです。

**👉 `Packages/manifest.json` に、必要な依存関係（URLやバージョン）を一行テキスト追記するだけ！**

プロジェクトを開く前にこの JSON を書き換えておけば、Unity エディタが起動した直後（またはバッチモード実行時）に「パッケージの解決・ダウンロード・ソースコードの展開・アセンブリの再コンパイル」までの全プロセスを**自動で進行**してくれます。

自動生成ツールは、外部ライブラリの `DLL` や `ソースコード` を直接自力で配置する必要はありません。全て `manifest.json` への追記（宣言的パッケージ管理）で完結します。
