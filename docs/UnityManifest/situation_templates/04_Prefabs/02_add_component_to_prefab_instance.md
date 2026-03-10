# シーン上のプレハブインスタンスにコンポーネントを追加する（Override）

## 目的
シーン上の `PrefabInstance` に対してプレハブ本体には存在しない C# コンポーネントを追加した際、
`.unity` ファイルに `stripped GameObject` と `m_AddedComponents` という特殊な構造が生成される仕組みを確認する。

> **参照ドキュメント**: `04_2_monobehaviour_prefab_override.md`

## 前提条件
- シーン上にプレハブがインスタンス配置されていること（`PrefabInstance` が存在）
- 追加したい MonoBehaviour スクリプトが存在すること

## 手順
- [ ] Hierarchy 上のプレハブインスタンスを選択し、Inspector で「Add Component」からスクリプトをアタッチする
- [ ] シーンを保存し、`.unity` ファイルを確認する:
  1. **`stripped` GameObject の生成**: プレハブ内の対象 GameObject のクローンとして、`stripped` フラグがついた `GameObject` ブロックが生成される:
     ```yaml
     --- !u!1 &{fileID} stripped
     GameObject:
       m_CorrespondingSourceObject: {fileID: (プレハブ内のGO fileID), guid: (prefab guid), type: 3}
       m_PrefabInstance: {fileID: (PrefabInstance の fileID)}
     ```
  2. **MonoBehaviour ブロックの生成**: 追加されたコンポーネント実体。`m_GameObject` が stripped GO を指す
  3. **`PrefabInstance.m_AddedComponents` への追記**:
     ```yaml
     m_AddedComponents:
     - targetCorrespondingSourceObject: {fileID: ..., guid: ..., type: 3}
       addedObject: {fileID: (MonoBehaviour の fileID)}
     ```

## 期待される差分 (または検証ポイント)
- [ ] 通常の GameObject へのアタッチとは異なる「stripped + m_AddedComponents」の3点セット構造が生成されること
- [ ] この方式が「パッケージ内の Immutable プレハブ」を書き換えずに機能拡張する唯一の方法であること
- [ ] 複雑さを避けたい場合は「Apply All」でプレハブ本体に反映するのが推奨であること（次シチュエーション参照）
