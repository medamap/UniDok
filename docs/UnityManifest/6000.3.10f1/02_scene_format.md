# 02. Scene Format (.unity)

Unityのシーンファイル (`.unity`) は、YAML形式でシリアライズされた GameObject と Component の集合体です。
このドキュメントでは、空のシーンに「Cube」を1つ配置した際に生成される YAML の構造を解析します。

## シーン構造の基本原則

1. **ファイルID (fileID)**
   - ファイル内の各ブロック（GameObject や Component）は `--- !u!{ClassID} &{fileID}` というヘッダで始まります。
   - `!u!1` は GameObject、`!u!4` は Transform を意味します（これらはUnity特有のクラスIDです）。
   - `&{fileID}` はこのファイル内で一意のローカルIDです。

2. **参照関係 (Reference)**
   - GameObject は自身のアタッチされているコンポーネントのリスト (`m_Component`) を持ち、それぞれの `fileID` を参照します。
   - 逆に、各コンポーネントは自身がアタッチされている GameObject を `m_GameObject: {fileID: ...}` として参照します。

---

## 最小アトミック操作の解析: Cubeの配置

シーンに「Cube」を1つ配置して保存すると、以下の5つの主なブロックが追加されます。

### 1. GameObject
Cube本体の定義です。
```yaml
--- !u!1 &1361898539
GameObject:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  serializedVersion: 6
  m_Component:
  - component: {fileID: 1361898543} # Transform
  - component: {fileID: 1361898542} # MeshFilter
  - component: {fileID: 1361898541} # MeshRenderer
  - component: {fileID: 1361898540} # BoxCollider
  m_Layer: 0
  m_Name: Cube
  m_TagString: Untagged
  m_Icon: {fileID: 0}
  m_NavMeshLayer: 0
  m_StaticEditorFlags: 0
  m_IsActive: 1
```

### 2. Transform (ClassID: 4)
位置・回転・スケールの情報です。
```yaml
--- !u!4 &1361898543
Transform:
  m_GameObject: {fileID: 1361898539}
  serializedVersion: 2
  m_LocalRotation: {x: 0, y: 0, z: 0, w: 1}
  m_LocalPosition: {x: 0.5, y: 0.35, z: 0.5}   # 配置された座標
  m_LocalScale: {x: 1, y: 1, z: 1}
  m_Children: []
  m_Father: {fileID: 0}                        # 親オブジェクトなし
```

### 3. MeshFilter (ClassID: 33)
どのメッシュ（形状）を使用するかを定義します。
CubeのメッシュはUnityの内蔵アセット (guid: 0000000000000000e000000000000000) が指定されます。
```yaml
--- !u!33 &1361898542
MeshFilter:
  m_GameObject: {fileID: 1361898539}
  m_Mesh: {fileID: 10202, guid: 0000000000000000e000000000000000, type: 0}
```

### 4. MeshRenderer (ClassID: 23)
描画設定です。デフォルトのLitマテリアルが割り当てられます。
```yaml
--- !u!23 &1361898541
MeshRenderer:
  m_GameObject: {fileID: 1361898539}
  m_Enabled: 1
  m_CastShadows: 1
  m_ReceiveShadows: 1
  m_Materials:
  - {fileID: 2100000, guid: 31321ba15b8f8eb4c954353edc038b1d, type: 2}
  # （以下省略: ライティングやシャドウの詳細設定）
```

### 5. BoxCollider (ClassID: 65)
物理衝突判定用のコンポーネントです。
```yaml
--- !u!65 &1361898540
BoxCollider:
  m_GameObject: {fileID: 1361898539}
  m_IsTrigger: 0
  m_Enabled: 1
  m_Size: {x: 1, y: 1, z: 1}
  m_Center: {x: 0, y: 0, z: 0}
```

### 6. SceneRoots への登録
シーンファイルの末尾にある `SceneRoots` リストに、ルートとなる Transform の ID が追加されます。
これにより、シーン直下に展開されるオブジェクトのエントリポイントが定義されます。
```yaml
--- !u!1660057539 &9223372036854775807
SceneRoots:
  m_ObjectHideFlags: 0
  m_Roots:
  ...
  - {fileID: 1361898543}  # ここに Cube の Transform ID が追加される
```
