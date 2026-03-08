# 03. Prefab Format (.prefab)

Unityのプレハブ（Prefab）は、設定済みのGameObjectとそのコンポーネント群を独立したアセットとして保存したものです。
シーンに存在するオブジェクトを Projectビューにドラッグ＆ドロップしてプレハブ化した場合のファイル構造（`.prefab`）と、シーン側（`.unity`）の変化を解析します。

## 1. プレハブの生成構造 (.prefab と .meta)

プレハブ化操作を行うと、指定したフォルダに `.prefab` ファイルと対になる `.meta` ファイルが作成されます。

### `.meta` ファイル
他のアセットと同様に固有の GUID を持ちます。シーンからのプレハブ参照はこの GUID を介して行われます。
```yaml
fileFormatVersion: 2
guid: 9cb623ecc4c094ba3af4a415e698d400
PrefabImporter:
  # ...
```

### `.prefab` ファイル
プレハブの中身は、**根本的にシーン (`.unity`) と全く同じ YAML 構造**を持っています。
（`GameObject` (1), `Transform` (4), `MeshRenderer` (23) 等が互いに `fileID` で参照し合う構成です）。

異なるのは、この `.prefab` ファイル自体が一つの独立した参照空間になっている点だけです。
```yaml
--- !u!1 &7936761785784279839
GameObject:
  m_Name: RedCube
  m_Component:
  - component: {fileID: 7586418234751502550} # 内部のTransform
  # ...
```

---

## 2. シーン側の変化 (PrefabInstance)

ゲームオブジェクトがプレハブ化されると、シーンデータ（`SampleScene.unity`）からは元の `GameObject` やコンポーネントの記述が**完全に消去（削除）**されます。
代わりに、それらを統合する **`PrefabInstance` (ClassID: 1001)** という単一のブロックが生成されます。

### PrefabInstance の構造
これがシーン内における「プレハブの実体（インスタンス）」です。

```yaml
--- !u!1001 &7796614888791655571
PrefabInstance:
  m_SourcePrefab: {fileID: 100100000, guid: 9cb623ecc4c094ba3af4a415e698d400, type: 3}
  m_Modification:
    m_TransformParent: {fileID: 0}
    m_Modifications:
    - target: {fileID: 7586418234751502550, guid: 9cb623ecc4c094ba3af4a415e698d400, type: 3}
      propertyPath: m_LocalPosition.x
      value: 1
    # （... 座標、回転、名前などの例外的な上書きデータが続く）
```

#### 重要ポイント:
1. **`m_SourcePrefab`**: 参照元のプレハブの GUID を指定します。（今回の場合は `9cb6...`）
2. **`m_Modifications` (プレハブオーバーライド)**: 
   プレハブ元の設定から「このシーン特有」に変更されているプロパティの差分リストです。
   主に Transform の座標（`m_LocalPosition` など）がここに列挙されます。
   プレハブ内の特定のコンポーネント（targetのfileID）のプロパティ（propertyPath）に対して値を上書き（value）する仕組みです。
3. **`SceneRoots`の更新**: 
   元の Transform の ID ではなく、この新しく生成された `PrefabInstance` の ID が `SceneRoots` に登録されます。

## 自動生成における要点
1. プレハブを自動生成するには、シーンファイルと同じルールで `.prefab` YAMLを組み立て、`.meta` に GUID を割り当てる。
2. そのプレハブをシーン内に配置（インスタンス化）するには、シーン側のYAMLに `PrefabInstance (1001)` を追加し、`m_SourcePrefab` にプレハブの GUID を指定する。
3. プレハブの座標を指定したい場合は、`PrefabInstance` 内の `m_Modifications` リストに `m_LocalPosition.x` などのプロパティ上書き定義を挿入する。
