# 08. uGUI Base Format (Canvas & EventSystem)

Unity で UI（uGUI）のルート要素となる **Canvas** をシーンに追加した際、自動的に生成されるオブジェクトとコンポーネントの YAML フォーマットを解析しました。
UI 要素は通常の 3D メッシュとは異なる独自のクラス構造（RectTransform等）を持ちます。

## 1. 生成される GameObject の構成
Canvas を作成するだけで、シーン内には **2つの** 主要な GameObject が生成されます。

1. **Canvas**: UI 要素の描画ルート
2. **EventSystem**: クリックやタッチ入力の処理ルート

それぞれの YAML 上でのシリアライズ構成を見ていきます。

---

## 2. EventSystem ブロックの構造
イベント処理系は、基本的に組み込みの `MonoBehaviour (ClassID: 114)` として実装されています。

```yaml
--- !u!1 &502653663
GameObject:
  m_Name: EventSystem
  m_Component:
  - component: {fileID: 502653666} # Transform
  - component: {fileID: 502653665} # EventSystem (MonoBehaviour)
  - component: {fileID: 502653664} # StandaloneInputModule (MonoBehaviour)
--- !u!114 &502653665
MonoBehaviour:
  m_GameObject: {fileID: 502653663}
  m_Script: {fileID: 11500000, guid: 76c392e42b5098c458856cdf6ecaaaa1, type: 3}
  m_EditorClassIdentifier: UnityEngine.UI::UnityEngine.EventSystems.EventSystem
```
UIの自動生成においては、シーンに最低1つこの EventSystem ブロックの塊を生成して配置する必要があります。（配置しないとボタン等が一切反応しません）

---

## 3. Canvas ブロックの構造
Canvas インスタンスは、UI を司るための**専用の組み込みクラス**と、いくつかのアシスト用 `MonoBehaviour` の集合体です。

```yaml
--- !u!1 &1887417831
GameObject:
  m_Name: Canvas
  m_Layer: 5 # [重要] UI レイヤー(5番)が指定される
  m_Component:
  - component: {fileID: 1887417835} # RectTransform
  - component: {fileID: 1887417834} # Canvas
  - component: {fileID: 1887417833} # CanvasScaler (MonoBehaviour)
  - component: {fileID: 1887417832} # GraphicRaycaster (MonoBehaviour)
```

### 3-1. RectTransform (ClassID: 224)
UI 要素の最も大きな特徴は、通常の `Transform (ClassID: 4)` ではなく `RectTransform (ClassID: 224)` を持つことです。

```yaml
--- !u!224 &1887417835
RectTransform:
  m_GameObject: {fileID: 1887417831}
  m_LocalPosition: {x: 0, y: 0, z: 0} # 以前と同じ
  # 追加プロパティ
  m_AnchorMin: {x: 0, y: 0}
  m_AnchorMax: {x: 0, y: 0}
  m_AnchoredPosition: {x: 0, y: 0}
  m_SizeDelta: {x: 0, y: 0}
  m_Pivot: {x: 0, y: 0}
```
自動生成ツールで UI を構築する場合、コンポーネント配列の先頭には**必ず `Transform (4)` ではなく `RectTransform (224)` を生成してひも付ける**必要があります。

### 3-2. Canvas (ClassID: 223)
UI の描画モード（Overlay, Camera, WorldSpace）を決定するコアコンポーネントです。

```yaml
--- !u!223 &1887417834
Canvas:
  m_GameObject: {fileID: 1887417831}
  m_RenderMode: 0 # 0=ScreenSpaceOverlay, 1=ScreenSpaceCamera, 2=WorldSpace
  m_ReceivesEvents: 1
  m_SortingLayerID: 0
  m_SortingOrder: 0
```

### 3-3. CanvasScaler & GraphicRaycaster
これらは独立したクラスIDを持たず、内蔵パッケージに含まれる `MonoBehaviour` として動作します。
- `UnityEngine.UI::UnityEngine.UI.CanvasScaler` (解像度に応じたスケーリング制御)
- `UnityEngine.UI::UnityEngine.UI.GraphicRaycaster` (Canvas内でのクリック判定)

---

## 結論とオートメーションへの教訓
AIや自動生成ツールが UI (uGUI) 要素を生成・操作する場合の法則は以下の通りです。

1. **レイヤーの指定**: 全ての UI `GameObject` の `m_Layer` は **5** (UIレイヤー) に設定する。
2. **RectTransform**: 全ての UI 要素は `Transform` の代わりに `RectTransform (224)` を使う。
3. **Canvas への依存**: 任意の UI コンポーネント (Image, Text, Button 等) は、ヒエラルキーをさかのぼった際に必ず `Canvas (223)` を持つオブジェクトの子である必要がある。
4. **イベント系の忘れ忘れ防止**: ユーザーとのインタラクションを持たせたいシーンには、必ず独立した `EventSystem` GameObject を配置する。
