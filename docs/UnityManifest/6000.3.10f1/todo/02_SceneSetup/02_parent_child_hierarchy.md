# GameObject を別の GameObject の子として配置する（Parent-Child 階層）

## 目的
あるオブジェクトを別のオブジェクトの子に設定したとき、`.unity` ファイル上の
`Transform.m_Father` と `Transform.m_Children` がどう変化するかを確認する。

> **参照ドキュメント**: `02_scene_format.md`

## 前提条件
- 2つ以上の GameObject がシーンに存在すること（例: Cube と Sphere）

## 手順
- [ ] Hierarchy で Sphere を Cube の上にドラッグして子に設定する
- [ ] シーンを保存する
- [ ] `.unity` ファイルを開き、以下を確認する:
  - 親（Cube）の `Transform` ブロック: `m_Children` のリストに Sphere の Transform fileID が追記されること
  - 子（Sphere）の `Transform` ブロック: `m_Father` が Cube の Transform fileID に変わること（`fileID: 0` → 親の ID）

## 期待される差分 (または検証ポイント)
- [ ] 親の `m_Children: [{fileID: xxx}]` に子の Transform ID が追加される
- [ ] 子の `m_Father: {fileID: xxx}` が `0` から親の Transform ID に変わる
- [ ] `SceneRoots` には**親（Cube）の Transform ID のみ**が残り、子（Sphere）のIDは消えること（ルートから除外）
