# C# スクリプト (MonoBehaviour) を GameObject にアタッチする

## 目的
カスタム `MonoBehaviour` スクリプトをシーン上のオブジェクトにアタッチした際、
その GUID による参照と `[SerializeField]` フィールドの値がどう YAML で記録されるかを確認する。

> **参照ドキュメント**: `04_monobehaviour_format.md`, `07_csproj_format.md`

## 前提条件
- シーン上に GameObject が1つ以上あること
- `Assets/` 配下に `MonoBehaviour` を継承した `.cs` スクリプトが存在すること

## 手順
- [ ] `Assets/UniDok/SampleBehaviour.cs` を新規作成する（`[SerializeField] int intField;` を持つ MonoBehaviour）:
  ```csharp
  using UnityEngine;
  public class SampleBehaviour : MonoBehaviour
  {
      [SerializeField] private int intField;
  }
  ```
- [ ] スクリプト作成後、対応する `.meta` ファイルに GUID が記録されていることを確認する
- [ ] 新しいスクリプトを GameObject にドラッグ＆ドロップしてアタッチする
- [ ] シーンを保存し、`.unity` ファイルを確認する:
  - 対象 `GameObject` ブロックの `m_Component` に MonoBehaviour の fileID が追加されること
  - 新しい `--- !u!114` (MonoBehaviour) ブロックに以下が記録されること:
    - `m_Script: {fileID: 11500000, guid: (スクリプトの.metaにあるGUID), type: 3}`
    - `m_EditorClassIdentifier: Assembly-CSharp::SampleBehaviour`
    - `intField: 0` （SerializeField の初期値）

## 期待される差分 (または検証ポイント)
- [ ] `m_Script.fileID: 11500000` が「外部スクリプトアセット」を示すマジックナンバーであること
- [ ] GUID がスクリプトの `.meta` ファイルの GUID と一致していること
- [ ] `.csproj` ファイルは Unity が自動再生成するため、手動で操作する必要はないこと
