# 初期 manifest.json の内容を確認する

## 目的
Universal 3D テンプレートから作成された際の `Packages/manifest.json` の初期依存パッケージリストと、
各パッケージ指定形式（Registry / Git URL / Local）の書式を確認する。

> **参照ドキュメント**: `06_packages.md`, `10_package_manager_format.md`

## 前提条件
- Unity 6000.3.10f1 で Universal 3D プロジェクトが作成済みであること

## 手順
- [ ] `Packages/manifest.json` を開く
- [ ] 初期依存パッケージ一覧を確認する:
  - URP 本体: `com.unity.render-pipelines.universal: 17.3.0`
  - uGUI: `com.unity.ugui: 2.0.0`
  - InputSystem: `com.unity.inputsystem: 1.18.0`
  - その他 `com.unity.modules.*` 系が全てバージョン `1.0.0` で記載されていること
- [ ] パッケージ指定形式の3パターンを確認する:
  1. Unity Registry (公式): `"com.unity.xxx": "1.0.0"` （バージョン番号のみ）
  2. Git URL: `"com.author.package": "https://github.com/..."` （URLを指定）
  3. ローカルパス: `"com.author.package": "file:../../MyLocalPackage"` （ローカルパスを指定）

## 期待される差分 (または検証ポイント)
- [ ] `manifest.json` が単純な JSON 形式（YAML ではない）で記述されていること
- [ ] `com.unity.modules.*` は全て `"1.0.0"` と記載されること（実際のモジュールは Unity 本体内蔵）
- [ ] パッケージ追加後に `packages-lock.json` が生成され、Git パッケージにはコミットハッシュが記録されること
