# SerializeField の値を変更する

## 目的
Inspector 上で `[SerializeField]` フィールドの値を変更した場合に、
`.unity` ファイルの該当 MonoBehaviour ブロックの末尾にある値のみが書き換わることを確認する。

> **参照ドキュメント**: `04_monobehaviour_format.md`

## 前提条件
- MonoBehaviour がアタッチされた GameObject がシーンに存在すること
- スクリプトに `[SerializeField]` フィールドが定義されていること

## 手順
- [ ] Inspector で MonoBehaviour コンポーネントの `intField` を `0` から `42` に変更する
- [ ] シーンを保存する
- [ ] `.unity` ファイルを確認し、対象 `MonoBehaviour` ブロック末尾の `intField` 値が変わっていることを確認:
  ```yaml
  # 変更前
  intField: 0
  # 変更後
  intField: 42
  ```
- [ ] `m_Script` の guid や `m_EditorClassIdentifier` など、関係のないプロパティは変化しないことを確認する

## 期待される差分 (または検証ポイント)
- [ ] 変化するのは `intField: 42` の1行だけ（他のプロパティは変わらない）
- [ ] `string` 型フィールドの場合は `stringField: "hello"` のように記録される
- [ ] 他の `GameObject` への参照型は `objectRef: {fileID: xxx, guid: yyy, type: 2}` 形式で記録される
