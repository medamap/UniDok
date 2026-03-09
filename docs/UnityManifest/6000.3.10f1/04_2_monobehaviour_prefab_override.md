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

## 自動生成自動化における要点と「イミュータブル（不変）プレハブ」への対応

この「シーン固有のコンポーネントを追加する」挙動は YAML の構造が複雑になります (`stripped` オブジェクトや `m_AddedComponents` へのリンク作成などが必要)。
当初は「元のプレハブ本体を直接書き換える方がシンプル」と考えられましたが、**Unity のパッケージ指向アーキテクチャにおいては、この「オーバーライド」こそが必須の機能となります。**

### パッケージ内プレハブは「イミュータブル（書き換え不可）」
VRChat SDK やその他のサードパーティ製パッケージ（`Packages/` 以下のアセット）に含まれるプレハブは、基本的に読み取り専用（Immutable）として扱われます。
これらの大元のアセットを直接書き換えてしまうと、パッケージのアップデート時にすべて上書きされて消滅してしまうためです。

したがって、自動生成スクリプトにおいては以下の2つのアプローチを状況に応じて使い分ける必要があります：

**アプローチA: プロジェクト・ローカルのプレハブ (Mutable)**
自分たちのプロジェクト (`Assets/` 以下) で完全にコントロール可能なプレハブであれば、前述のように **`.prefab` ファイル自体に直接コンポーネントを追記して "Apply All" 同等の状態を作り出す** のが YAML 生成コストの観点から最適です。

**アプローチB: パッケージ由来のプレハブ (Immutable)**
外部の不変プレハブに対して独自のスクリプト（例: VRChatのアバターに独自のギミックコンポーネントを追加するなど）をアタッチしたい場合は、大元のパッケージ `.prefab` を汚染してはなりません。
この場合、自動生成ツールはあえて **「複雑な Scene Override（`PrefabInstance` の `m_AddedComponents` と `stripped` GameObject）」を精緻に生成する** か、あるいは **「Prefab Variant（既存のプレハブを継承した新しいローカルのプレハブ）」を生成する** ロジックを実装する必要があります。

この複雑なオーバーライドの YAML 構造（`TargetCorrespondingSourceObject` を使ったリンク）を正確に読み解けたことは、パッケージベースの開発を自動化する上で「避けては通れない壁」を突破したことを意味します。
