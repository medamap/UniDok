# GameObject をプレハブ化し、シーンに配置する

## 目的
シーン上の GameObject を Prefab アセットとして保存した際の `.prefab` ファイル構造と、
シーン側で元の GameObject が `PrefabInstance (1001)` に置き換わる変化を確認する。

> **参照ドキュメント**: `03_prefab_format.md`

## 前提条件
- シーンに GameObject（例: Cube）が配置済みであること
- `Assets/Prefabs/` などの保存先フォルダが存在すること

## 手順
- [ ] Hierarchy 上の GameObject を Project ビューの `Assets/Prefabs/` フォルダへドラッグ＆ドロップしてプレハブ化する
- [ ] 生成された `.prefab` ファイルをテキストで開き、内部構造を確認する:
  - `.prefab` の中身はシーン `.unity` と同じ YAML 構造であること
  - ファイル自体が独立した参照空間になっていること（内部の fileID が `.unity` とは別の長い数値）
- [ ] 対応する `.meta` ファイルを確認し GUID を記録する
- [ ] シーン `.unity` ファイルを確認し、元の `GameObject` ブロックが消え `PrefabInstance (1001)` ブロックが生成されていることを確認する:
  ```yaml
  --- !u!1001 &{fileID}
  PrefabInstance:
    m_SourcePrefab: {fileID: 100100000, guid: (プレハブの.metaのGUID), type: 3}
    m_Modification:
      m_Modifications:
      - target: ...
        propertyPath: m_LocalPosition.x
        value: ...
  ```

## 期待される差分 (または検証ポイント)
- [ ] `.prefab` ファイルと `.meta` ファイルがペアで生成されること
- [ ] シーン側で元の GameObject 群が削除され `PrefabInstance (1001)` 1ブロックに集約されること
- [ ] `m_SourcePrefab.guid` がプレハブの `.meta` の `guid` と一致していること
- [ ] シーン固有の Transform 位置は `m_Modifications` リストの `propertyPath: m_LocalPosition.x` 等として記録されること
