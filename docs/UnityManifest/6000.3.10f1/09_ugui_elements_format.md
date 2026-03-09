# 09. uGUI Elements Format (Panel / Image / RectTransform)

UIの基礎である Canvas の子要素として、背景となる **Panel (Image)** を配置した際の YAML の挙動を解析しました。
ここから「UI要素特有の親子関係」や「レイアウト構成（アンカー）」の仕組みが見えてきます。

## 1. uGUI オブジェクトの構成要素
Panel は単体で生成されますが、以下の 3つのコンポーネントが必須セットになっています。

```yaml
--- !u!1 &1590368586
GameObject:
  m_Name: Panel
  m_Layer: 5 # Canvas同様、必ず 5 (UI)
  m_Component:
  - component: {fileID: 1590368587} # RectTransform
  - component: {fileID: 1590368589} # CanvasRenderer
  - component: {fileID: 1590368588} # Image (Type: MonoBehaviour)
```
UI要素を描画させるためには、形状を保つ `RectTransform` と、UI描画のパイプラインに登録するための `CanvasRenderer`、そして実際の絵を出す `Image` などのコンポーネントがセットで必要です。

## 2. UIの親子関係とレイアウト (RectTransform)
通常の 3D オブジェクトは `Transform` で親子関係を持ちますが、UI要素は `RectTransform` 側で親となる Canvas 等を指定します。
さらに、「アンカー (Anchor)」と呼ばれる画面リサイズに対応するための特殊な座標系を持っています。

```yaml
--- !u!224 &1590368587
RectTransform:
  m_GameObject: {fileID: 1590368586}
  m_Father: {fileID: 1887417835} # 【重要】親となる Canvas の RectTransform の ID
  m_LocalPosition: {x: 0, y: 0, z: 0} # Zファイティング防止・奥行き等で使用
  m_LocalScale: {x: 1, y: 1, z: 1}
  
  # レイアウト・アンカー情報 (※ Panel は画面全体に Stretch される設定)
  m_AnchorMin: {x: 0, y: 0}
  m_AnchorMax: {x: 1, y: 1}
  m_AnchoredPosition: {x: 0, y: 0}
  m_SizeDelta: {x: 0, y: 0}
  m_Pivot: {x: 0.5, y: 0.5}
```
### AI自動生成への応用パターン
自動生成で UI をレイアウトする場合、`RectTransform` のパラメータ調整だけで画面配置が完了します。
- **全画面カバー (Stretch) の場合:**
  - `m_AnchorMin: {x: 0, y: 0}`, `m_AnchorMax: {x: 1, y: 1}` とする
  - 余白を 0 にするには `m_AnchoredPosition: {x:0, y:0}` と `m_SizeDelta: {x:0, y:0}`
- **中央固定サイズ (Center) の場合:**
  - `m_AnchorMin: {x: 0.5, y: 0.5}`, `m_AnchorMax: {x: 0.5, y: 0.5}` とする
  - `m_SizeDelta: {x: 幅, y: 高さ}` で実サイズを指定する

## 3. Image コンポーネント (MonoBehaviour - ClassID: 114)
UI の背景やアイコンを描画する要素は、内部的には C# スクリプト (`MonoBehaviour`) として動作しています。

```yaml
--- !u!114 &1590368588
MonoBehaviour:
  m_GameObject: {fileID: 1590368586}
  m_Script: {fileID: 11500000, guid: fe87c0e1cc204ed48ad3b37840f39efc, type: 3}
  m_EditorClassIdentifier: UnityEngine.UI::UnityEngine.UI.Image
  
  # Image 固有のプロパティ
  m_Color: {r: 1, g: 1, b: 1, a: 0.392} # 半透明の白
  m_RaycastTarget: 1 # クリック判定を受けるか
  m_Sprite: {fileID: 10907, guid: 0000000000000000f000000000000000, type: 0} # デフォルトの角丸スプライト
  m_Type: 1 # 描画モード (0: Simple, 1: Sliced, 2: Tiled, 3: Filled)
```
- **`m_Sprite`** の `guid` に指定されている `0000000000000000f000000000000000` は、Unityエンジンのビルトインアセット（Background画像）の予約済みIDです。
- 自動生成時に自作の画像を使いたい場合は、画像（`.png` 等）の `.meta` にある GUID をここに差し替えるだけで適用されます。

## 結論
uGUI を階層化していくためのパズルピース（親子関係の繋ぎ方、レイアウト、画像指定）が出揃いました。
AI 側で `m_Father` と `RectTransform` のアンカーを計算し、`Image` に色・スプライトを流し込むテキスト出力を作れば、複雑にネストされたウィンドウUIなども完全にコードから事前構築が可能です。

---

## 4. Panel の子 Panel — stretch-to-parent パターン (ネスト)

既存の Panel の子として、さらに Panel を追加した場合の YAML 差分を解析します。

### 親 Panel の変化: `m_Children` への追加
子 Panel を追加すると、**親の `RectTransform` の `m_Children` リストに子の fileID が追記**されます。

```yaml
--- !u!224 &1590368587   # 親 Panel の RectTransform
RectTransform:
  m_Children:
  - {fileID: 1782902524}  # ← 追加された子 Panel の RectTransform ID
  m_Father: {fileID: 1887417835}  # 親は Canvas
```

### 子 Panel 本体の構造
子 Panel は、親 Panel と**全く同じ構成要素**（`GameObject` + `RectTransform` + `Image` + `CanvasRenderer`）で構成されます。

```yaml
--- !u!1 &1782902523
GameObject:
  m_Name: TopUI             # ← 子 Panel の名前
  m_Layer: 5
  m_Component:
  - component: {fileID: 1782902524}   # RectTransform のみ (Canvas/Image は親からの継承)

--- !u!224 &1782902524
RectTransform:
  m_Father: {fileID: 1590368587}  # 【重要】親 Panel の RectTransform ID を指定
```

### アンカーパターンの比較

| パターン | AnchorMin | AnchorMax | AnchoredPosition | SizeDelta | Pivot | 用途 |
|---|---|---|---|---|---|---|
| **全画面 Stretch** | `{x:0, y:0}` | `{x:1, y:1}` | `{x:0, y:0}` | `{x:0, y:0}` | `{x:0.5, y:0.5}` | 親に完全フィット（Canvas や Panel の背景） |
| **上部固定 (Top Anchor)** | `{x:0, y:1}` | `{x:1, y:1}` | `{x:0, y:-365}` | `{x:0, y:365}` | `{x:0.5, y:0}` | 上部固定・高さ 365px のヘッダー的な要素 |
| **中央固定サイズ** | `{x:0.5, y:0.5}` | `{x:0.5, y:0.5}` | `{x:0, y:0}` | `{x:幅, y:高さ}` | `{x:0.5, y:0.5}` | 中央固定・サイズ指定 |

> [!NOTE]
> **Top Anchor の計算方法**
> - `m_AnchorMin.y: 1` / `m_AnchorMax.y: 1` → 上辺に固定
> - `m_AnchoredPosition.y: -365` → Pivot から上辺まで 365px 下（負値 = 下方向）
> - `m_SizeDelta.y: 365` → 高さ 365px
> - `m_Pivot.y: 0` → 要素の下辺を基準点とし、`AnchoredPosition` が下辺の位置を指す

### AI 自動生成への応用
```
子 Panel を追加する手順:
1. 子の GameObject・fileID を発行する
2. 親 RectTransform の m_Children にその fileID を追記
3. 子の RectTransform の m_Father に親の RectTransform fileID を指定
4. アンカーパターンを目的に合わせて m_AnchorMin / m_AnchorMax / m_SizeDelta で指定
```
