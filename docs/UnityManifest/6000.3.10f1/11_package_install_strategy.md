# 11. パッケージインストール戦略

今回の実験を通じて確立した、コアフレームワーク群の依存関係と自動インストール戦略をまとめます。

---

## 1. コアパッケージの依存関係グラフ

```
UniTask  ─────────────────────────────────────────► (単独・依存なし)
VContainer ───────────────────────────────────────► (単独・依存なし)
R3 ──────────────────────────────────────────────► NuGetForUnity 必須
                                                    + NuGet BCL 依存群
MessagePack ────────────────────────────────────► NuGetForUnity 必須
                                                    + NuGet BCL 依存群
MessagePipe (VContainer flavor) ─┬──► UniTask
                                  └──► VContainer
                                       (両方が先にインストール済みである必要がある)
```

---

## 2. 推奨インストール順序

R3・UniTask・MessagePack・VContainer・MessagePipe の5パッケージを全て入れる場合の、**デッドロックを回避する推奨順序**は以下の通りです。

### ステップ 1: NuGetForUnity を先にインストール

R3・MessagePack は NuGet DLL を必要とするため、NuGet の管理ツールを最初に用意します。
また `HeadlessBuilder.cs` も同時にプロジェクト内に配置しておきます。

```json
"com.github-glitchenzo.nugetforunity": "https://github.com/GlitchEnzo/NuGetForUnity.git?path=/src/NuGetForUnity"
```

### ステップ 2: 純粋 UPM パッケージを manifest.json に追記

NuGet 依存を持たないパッケージは先にまとめて登録します。

```json
"com.cysharp.unitask": "https://github.com/Cysharp/UniTask.git?path=src/UniTask/Assets/Plugins/UniTask",
"jp.hadashikick.vcontainer": "https://github.com/hadashiA/VContainer.git?path=VContainer/Assets/VContainer#1.17.0",
"com.cysharp.messagepipe": "https://github.com/Cysharp/MessagePipe.git?path=src/MessagePipe.Unity/Assets/Plugins/MessagePipe",
"com.cysharp.messagepipe.vcontainer": "https://github.com/Cysharp/MessagePipe.git?path=src/MessagePipe.Unity/Assets/Plugins/MessagePipe.VContainer"
```

### ステップ 3: NuGet 依存パッケージの packages.config を作成

NuGet DLL が必要なパッケージ（R3・MessagePack）とその推移的依存を全て記述します。

```xml
<?xml version="1.0" encoding="utf-8"?>
<packages>
  <!-- R3 の依存 -->
  <package id="R3" version="1.3.0" manuallyInstalled="true" />
  <package id="Microsoft.Bcl.AsyncInterfaces" version="6.0.0" manuallyInstalled="true" />
  <package id="Microsoft.Bcl.TimeProvider" version="8.0.0" manuallyInstalled="true" />
  <package id="System.Threading.Channels" version="8.0.0" manuallyInstalled="true" />
  <!-- MessagePack の依存 -->
  <package id="MessagePack" version="3.1.4" manuallyInstalled="true" />
  <package id="MessagePack.Annotations" version="3.1.4" manuallyInstalled="true" />
  <package id="System.Collections.Immutable" version="8.0.0" manuallyInstalled="true" />
  <package id="Microsoft.NET.StringTools" version="17.8.3" manuallyInstalled="true" />
</packages>
```

> [!IMPORTANT]
> **R3 は OpenUPM 経由**（`manifest.json` の `scopedRegistries` および `"com.cysharp.r3": "1.3.0"`）、
> **MessagePack は Git URL 経由**（`"com.github.messagepack-csharp": "...#v3.1.4"`）でそれぞれ UPM パッケージを取得します。
> NuGet DLL のみでは Unity の UPM 側コード（エディタ拡張・型定義など）が揃わないため、両方が必要です。

### ステップ 4: manifest.json から UPM+NuGet 混在パッケージを一時除外した状態で NuGet 復元

UPM ラッパーコードが先にコンパイルされると DLL 不足でビルドが止まります。

```bash
# R3 の UPM パッケージ (com.cysharp.r3) と MessagePack の UPM パッケージを
# manifest.json から一時的に外した状態で以下を実行
<Unity Executable> -batchmode -nographics -quit -projectPath "<ProjectPath>" -executeMethod HeadlessBuilder.RestorePackages
```

### ステップ 5: manifest.json に UPM+NuGet 混在パッケージを戻して最終検証

```bash
<Unity Executable> -batchmode -nographics -quit -projectPath "<ProjectPath>"
# Exit code: 0 を確認する
```

### ステップ 6: ログで「後発エラー」がないか確認

```bash
grep "will not be loaded" ~/Library/Logs/Unity/Editor.log | tail -20
```
このコマンドで何も表示されなければインストール完了です。

---

## 3. 依存パッケージの管理戦略：静的管理 vs 動的解決

### 戦略 A: 静的テーブル管理（事前に既知の依存を記録しておく）

**概要**: パッケージごとに「何の NuGet DLL が必要か」を事前にリストアップしておき、インストール時はそのテーブルを参照して `packages.config` を生成する。

**メリット:**
- ✅ ネットワーク不要（インターネット接続がなくても動く）
- ✅ 処理がシンプルで高速
- ✅ CI/CD に組みやすい（冪等）

**デメリット:**
- ❌ パッケージバージョンが上がるたびに依存テーブルの更新が必要
- ❌ 初回調査・実験のコストが高い

**適しているケース**: バージョンを固定してプロダクション利用する環境

---

### 戦略 B: 動的解決（インストール後のエラーログを検査して追加する）

**概要**: 一旦インストールしてみてビルドを走らせ、ログに `Unable to resolve reference 'XXX'` が出たら `XXX` を NuGet に追加して再試行する、というフィードバックループを回す。

**メリット:**
- ✅ パッケージバージョンが変わっても自動追従できる
- ✅ 事前調査が不要

**デメリット:**
- ❌ 複数回の Unity 起動（ダウンロード→ビルド→エラー確認→再ダウンロード）が必要で遅い
- ❌ ループの終了条件（エラーがゼロになるまで）の実装が必要

**適しているケース**: 最新バージョンを常に追跡したいケース、自動フレームワーク構築

---

### 推奨: ハイブリッド戦略

実際の自動化フレームワークでは、**静的テーブルを基本**としつつ、**動的フォールバック**を組み合わせるのが最も現実的です。

```
既知の依存テーブル（静的）を優先適用
  ↓
インストール後にログを検査
  ↓
"Unable to resolve reference 'XXX'" が残っていれば XXX を NuGet に追加 (動的)
  ↓
再ビルドして Exit code: 0 かつ "will not be loaded" なしを確認
```

この方式であれば**通常は1回で終わり**（静的テーブルが当たる場合）、かつ**バージョンアップ時も壊れにくい**（動的フォールバックが補う）という両立が可能です。

---

## 4. パッケージ別インストール分類表（最終版）

| パッケージ | UPM 登録先 | NuGet DLL | 前提条件 |
|---|---|---|---|
| NuGetForUnity | Git URL | — | なし（最初に入れるべき） |
| UniTask | Git URL | — | なし |
| VContainer | Git URL (#バージョン固定推奨) | — | なし |
| R3 | OpenUPM (`com.cysharp.r3`) | `R3`, `Bcl.TimeProvider`, `Bcl.AsyncInterfaces`, `Threading.Channels` | NuGetForUnity |
| MessagePack | Git URL (`com.github.messagepack-csharp`) | `MessagePack`, `MessagePack.Annotations`, `Collections.Immutable`, `NET.StringTools` | NuGetForUnity |
| MessagePipe (Core) | Git URL (`com.cysharp.messagepipe`) | — | UniTask |
| MessagePipe.VContainer | Git URL (`com.cysharp.messagepipe.vcontainer`) | — | UniTask + VContainer |
