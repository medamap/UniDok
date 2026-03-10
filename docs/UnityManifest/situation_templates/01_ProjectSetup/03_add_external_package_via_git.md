# 外部パッケージを Git URL 経由で追加する

## 目的
`manifest.json` に Git URL でパッケージを追記し、Unity が自動的にダウンロード・依存解決する挙動と、
`packages-lock.json` にコミットハッシュが固定記録される仕組みを確認する。

> **参照ドキュメント**: `10_package_manager_format.md`, `11_package_install_strategy.md`

## 前提条件
- Unity プロジェクトが作成済みであること
- インターネット接続があること

## 手順 (例: UniTask を追加する場合)
- [ ] `Packages/manifest.json` の `dependencies` に以下を追記する:
  ```json
  "com.cysharp.unitask": "https://github.com/Cysharp/UniTask.git?path=src/UniTask/Assets/Plugins/UniTask"
  ```
- [ ] Unity Editor でプロジェクトを開く（または再フォーカス）
- [ ] Unity がパッケージを自動ダウンロードし、コンパイルが通ることを確認する
- [ ] `Packages/packages-lock.json` を開き、追加したパッケージのハッシュが記録されたことを確認する:
  ```json
  "com.cysharp.unitask": {
    "version": "https://github.com/...",
    "source": "git",
    "hash": "（コミットハッシュ）"
  }
  ```

## 期待される差分 (または検証ポイント)
- [ ] `manifest.json` に1行追記されるのみ（他のファイルは変わらない）
- [ ] `packages-lock.json` に新パッケージのエントリ（バージョン・source・hash）が追記される
- [ ] NuGet DLL を必要としない純粋 UPM パッケージ（UniTask, VContainer）は上記だけで完結すること
