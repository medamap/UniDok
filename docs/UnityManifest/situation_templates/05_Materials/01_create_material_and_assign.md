# マテリアル (.mat) を作成し MeshRenderer に割り当てる

## 目的
新規マテリアルを作成してオブジェクトに設定した際の `.mat` と `.meta` ファイルの構造、
そしてシーン側の `MeshRenderer.m_Materials` にある GUID 参照がどう書き換わるかを確認する。

> **参照ドキュメント**: `05_materials.md`, `05_2_material_assignment.md`

## 前提条件
- シーン上に MeshRenderer を持つ GameObject（Cube 等）が配置済みであること

## 手順
- [ ] Project ビューで右クリック → Create > Material を選択し `Red.mat` を作成する
- [ ] Inspector で Base Color を赤（R:1, G:0, B:0, A:1）に変更する
- [ ] `Red.mat` を Hierarchy 上の Cube にドラッグして割り当てる
- [ ] シーンを保存し、以下のファイルを確認する:

  **`Assets/Red.mat`** の内容:
  ```yaml
  --- !u!21 &2100000
  Material:
    m_Name: Red
    m_Shader: {fileID: 4800000, guid: 933532a4fcc9baf4fa0491de14d08ed7, type: 3}
    m_SavedProperties:
      m_Colors:
      - _BaseColor: {r: 1, g: 0, b: 0, a: 1}
  ```
  **`Assets/Red.mat.meta`** の内容:
  ```yaml
  fileFormatVersion: 2
  guid: (ランダムなGUID)
  NativeFormatImporter:
    mainObjectFileID: 2100000
  ```
  **`.unity` の MeshRenderer ブロック**:
  ```yaml
  MeshRenderer:
    m_Materials:
    - {fileID: 2100000, guid: (Red.mat.meta の GUID), type: 2}
  ```

## 期待される差分 (または検証ポイント)
- [ ] `.mat` ファイルのヘッダは `--- !u!21 &2100000` で固定であること（21 = Material ClassID）
- [ ] `.meta` の `guid` はファイル名変更後も変わらないこと（リンク不変の仕組み）
- [ ] `m_Materials[0].guid` がマテリアルの `.meta.guid` と一致していること
- [ ] `type: 2` = 「他のアセットファイルへの参照」であること（type: 0 同ファイル内、type: 3 ビルトイン）
