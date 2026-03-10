# 空のシーンに Cube（3Dオブジェクト）を配置する

## 目的
空のシーンに「Cube」を1つ追加し保存した際、`.unity` ファイルにどのような YAML ブロックが
追加されるかを確認する。GameObject, Transform, MeshFilter, MeshRenderer, BoxCollider の
5ブロックと SceneRoots への登録を最小単位で理解する。

> **参照ドキュメント**: `02_scene_format.md`

## 前提条件
- 空のシーンが開かれていること（SampleScene 等）

## 手順
- [ ] メニュー GameObject > 3D Object > Cube を実行する
- [ ] Scene を保存する (`Ctrl+S` / `Cmd+S`)
- [ ] `.unity` ファイルをテキストエディタで開き、以下の5ブロックが生成されいることを確認:
  1. `--- !u!1` (GameObject): `m_Name: Cube`、 `m_Component` に4要素
  2. `--- !u!4` (Transform): `m_LocalPosition`, `m_LocalRotation`, `m_LocalScale`, `m_Father: {fileID: 0}`
  3. `--- !u!33` (MeshFilter): `m_Mesh` に内蔵 Cube メッシュの GUID `0000000000000000e000000000000000`
  4. `--- !u!23` (MeshRenderer): `m_Materials` に内蔵 Lit マテリアル
  5. `--- !u!65` (BoxCollider): `m_Size: {x:1, y:1, z:1}`
- [ ] ファイル末尾の `SceneRoots` ブロックに Cube の Transform の fileID が追記されたことを確認する

## 期待される差分 (または検証ポイント)
- [ ] 各ブロックは `--- !u!{ClassID} &{fileID}` ヘッダで始まること
- [ ] `m_Father: {fileID: 0}` = 親なし（ルート）を意味すること
- [ ] MeshFilter の Mesh GUID が `0000000000000000e000000000000000`（Unity 内蔵アセット）であること
- [ ] `m_StaticEditorFlags: 0` が初期値（= static 未設定）であること
