# 04-3. Prefab Apply (プレハブへのオーバーライド反映)

シーン上で `PrefabInstance` に対して追加されたコンポーネント（前回解析した `stripped` GameObject経由の追加）を、Unity エディタ上で **"Apply All"**（プレハブ本体へ反映）した際の YAML の挙動を解析しました。

## .prefab ファイルの変化

"Apply All" を実行すると、独立したアセットである `RedCube.prefab` ファイルそのものに書き込みが行われます。

### 1. GameObject コンポーネント配列への追加
元のプレハブのルートにある `GameObject` ブロックの `m_Component` 配列の末尾に、新しいコンポーネントへの参照が追加されます。

```yaml
--- !u!1 &7936761785784279839
GameObject:
  m_Name: RedCube
  m_Component:
  - component: {fileID: 7586418234751502550} # Transform
  - component: {fileID: 6439578688047653725} # MeshFilter
  - component: {fileID: 7447779757550997119} # MeshRenderer
  - component: {fileID: 581803703590775414}  # BoxCollider
+ - component: {fileID: 8127604768786524905}  # 新しく追加された MonoBehaviour
```

### 2. MonoBehaviour ブロックの生成
ファイルの末尾に、通常のシーンへのアタッチ時と全く同じ構造の `MonoBehaviour (ClassID: 114)` ブロックが追加されます。

```yaml
--- !u!114 &8127604768786524905
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  m_GameObject: {fileID: 7936761785784279839} # ルート GameObject を逆参照
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {fileID: 11500000, guid: 63ebc911e7d4446258b56b6202a12aa7, type: 3}
  m_Name: 
  m_EditorClassIdentifier: Assembly-CSharp::UniDokSampleBehaviour
  intField: 0 # SerializedField の値
```

---

## 結論とオートメーションへの教訓

前回「シーン側で追加されたコンポーネント (Override) は YAML が極端に複雑になる」と述べましたが、
**それを "Apply All" によって Prefab 本体に反映させると、実は非常に素直で単純な YAML 構造（シーンファイルに直接作成した時とほぼ同じ構造）に着地する** ことがわかりました。

つまり、自動生成ツール（AIなど）が「コンポーネントがアタッチされたプレハブ」を生成したい場合は、
**この "Apply All" 後の `.prefab` ファイルの形を直接テキストとして書き出す** のが唯一の正解（スマートな方法）となります。
シーン側にややこしい `stripped` オブジェクトや `m_AddedComponents` を書く必要は一切ありません。
