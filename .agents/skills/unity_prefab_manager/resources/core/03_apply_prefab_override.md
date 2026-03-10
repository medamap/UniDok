# プレハブオーバーライドを Apply All でプレハブ本体に反映する

## 目的
プレハブインスタンスへの Override（コンポーネント追加）を「Apply All」でプレハブ本体の `.prefab` ファイルに
書き戻した際の YAML 差分を確認する。Override の複雑な構造が、シンプルな直書き構造に変換されることを確認する。

> **参照ドキュメント**: `04_3_prefab_apply.md`

## 前提条件
- シーン上のプレハブインスタンスに未適用のコンポーネント Override が存在すること（前シチュエーション後の状態）

## 手順
- [ ] Hierarchy 上のプレハブインスタンスを右クリック → 「Prefab」→「Apply All」を実行する
- [ ] `.prefab` ファイルを確認する:
  1. ルート GameObject の `m_Component` 末尾に MonoBehaviour の fileID が追加されていること:
     ```yaml
     m_Component:
     - ...（既存）
     + - component: {fileID: 8127604768786524905}  # 追加された MonoBehaviour
     ```
  2. ファイル末尾に通常の MonoBehaviour ブロック（シーンへの直接アタッチと同じ構造）が追加されていること
- [ ] シーン `.unity` ファイルを確認する:
  - `stripped` GameObject ブロックが消えていること
  - `PrefabInstance.m_AddedComponents` が空（またはエントリが削除）になっていること

## 期待される差分 (または検証ポイント)
- [ ] Apply All 後の `.prefab` は Override 前の複雑な構造ではなく「直接記述」のシンプルな形になること
- [ ] これが「コンポーネント付きプレハブをテキスト自動生成するときの正解フォーマット」であること
- [ ] 自動生成では「Apply All 後の .prefab 形式」を直接出力する方針が最適であること
