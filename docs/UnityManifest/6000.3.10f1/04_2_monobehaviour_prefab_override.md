# 04-2. MonoBehaviour Attachment to PrefabInstance (シーン内プレハブへのアタッチ)

プレハブ化されたオブジェクト (`PrefabInstance`) に対して、シーン上で個別に C# スクリプトをアタッチした場合の YAML の差分構造を解析しました。
これは「元のプレハブには存在しないコンポーネントを、特定のインスタンスにだけ独自に追加する」という特殊な状態を示すため、通常のオブジェクトへのアタッチとは異なるシリアライズが行われます。

## 1. Stripped GameObject の生成
プレハブのインスタンスに対してコンポーネントを追加すると、シーンファイル内に「プレハブ内の特定のターゲットオブジェクトのクローン」役割を持つ特殊な `GameObject` ブロックが生成されます。
これには `stripped` フラグが付きます。

```yaml
--- !u!1 &1361898539 stripped
GameObject:
  m_CorrespondingSourceObject: {fileID: 7936761785784279839, guid: 9cb623ecc4c094ba3af4a415e698d400, type: 3}
  m_PrefabInstance: {fileID: 7796614888791655571}
  m_PrefabAsset: {fileID: 0}
```
- `m_CorrespondingSourceObject` はプレハブ (`.prefab`) 空間内にある元の `GameObject` を指します。
- `m_PrefabInstance` はシーン内の対象となるインスタンスの ID を指します。

## 2. MonoBehaviour ブロックの生成
追加された C# スクリプト自体の実体ブロックが生成されます。これは通常の `GameObject` へのアタッチと全く同じ構造を持っていますが、親となる `GameObject` が先ほどの stripped されたオブジェクトになります。

```yaml
--- !u!114 &1361898544
MonoBehaviour:
  # ...
  m_GameObject: {fileID: 1361898539} # 先ほどの stripped GameObject を参照
  m_Script: {fileID: 11500000, guid: 63ebc911e7d4446258b56b6202a12aa7, type: 3}
  intField: 0
```

## 3. PrefabInstance の m_AddedComponents の更新
最も重要なのが、シーンファイル内でプレハブを繋ぎ止めている `PrefabInstance (1001)` ブロックへの追記です。
`m_Modification` オフセットデータの中にある `m_AddedComponents` 配列に、**「どのオブジェクトに対して、どのコンポーネントを追加したか」** という記録が残されます。

```yaml
    m_AddedComponents:
    - targetCorrespondingSourceObject: {fileID: 7936761785784279839, guid: 9cb623ecc4c094ba3af4a415e698d400, type: 3}
      insertIndex: -1
      addedObject: {fileID: 1361898544} # 先ほど生成された MonoBehaviour
```
- `targetCorrespondingSourceObject`: 追加先となるプレハブ内の GameObject を指定します。
- `addedObject`: 実際に追加する MonoBehaviour の fileID を指定します。

---

## 自動生成自動化における要点
この「プレハブに対してシーン固有のコンポーネントを追加する」挙動は YAML の構造が複雑になります (`stripped` オブジェクトや `m_AddedComponents` へのリンク作成などが必要)。

そのため、テキストによるオートメーション生成の観点においては、以下のベストプラクティスが推奨されます：

**推奨: 追加機能は「プレハブ本体 (.prefab)」に直接書き込む**
シーン側でプレハブに対するアドホックな上書き（追加コンポーネント）を行うのではなく、新しくアタッチしたい機能がある場合は、`.prefab` ファイル側で直接 `MonoBehaviour` を追加し、プレハブ自体を更新（あるいはバリエーションプレハブとして新造）する手法をベースにするのが、YAML 生成の計算量と複雑さを削減するための最善のアプローチです。
