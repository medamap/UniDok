# Horizontal / Vertical / Grid Layout と Element を用いた UI の整列

## 目的
uGUI で複数の要素を整列させるための `HorizontalLayoutGroup`, `VerticalLayoutGroup`, `GridLayoutGroup` の特性と、子のサイズを伝える `LayoutElement` の組み合わせ方をリサーチし、YAML での構造をドキュメント化する。

## 前提条件
親の UI オブジェクトに LayoutGroup コンポーネントがアタッチされていること。

## コンポーネント解説と設定パターン

### 1. Vertical & Horizontal Layout Group
子要素を縦または横に一列に並べる。子要素のサイズを親が上書きするかどうか (`Child Control Size`), 子要素を空間いっぱいに広げるか (`Child Force Expand`) が重要。

**ユースケース:** メニューリスト、ツールバーなど。

**YAML 出力例 (Horizontal):**
```yaml
--- !u!114 &{fileID}
MonoBehaviour:
  m_EditorClassIdentifier: UnityEngine.UI::UnityEngine.UI.HorizontalLayoutGroup
  m_Padding:
    m_Left: 10  m_Right: 10  m_Top: 10  m_Bottom: 10
  m_Spacing: 20
  m_ChildAlignment: 4     # 0:UpperLeft, 4:MiddleCenter など
  m_ChildControlWidth: 1  # 1=親が子の幅を上書きする
  m_ChildControlHeight: 1 # 1=親が子の高さを上書きする
  m_ChildForceExpandWidth: 0  # 0=子の推奨サイズを守る, 1=余白を埋めるまで広げる
  m_ChildForceExpandHeight: 1 # 高さは親枠内いっぱいに広げる
```

### 2. Grid Layout Group
タイル状に等間隔で子要素を並べる。`Cell Size` を親で一括指定するため、子のサイズは完全に無視される。

**ユースケース:** アイテムインベントリ、キャラクター選択画面など。

**YAML 出力例:**
```yaml
--- !u!114 &{fileID}
MonoBehaviour:
  m_EditorClassIdentifier: UnityEngine.UI::UnityEngine.UI.GridLayoutGroup
  m_CellSize: {x: 100, y: 100}
  m_Spacing: {x: 10, y: 10}
  m_StartCorner: 0 # UpperLeft
  m_StartAxis: 0   # Horizontal
  m_ChildAlignment: 0
  m_Constraint: 1  # 0=Flexible, 1=FixedColumnCount, 2=FixedRowCount
  m_ConstraintCount: 3
```

### 3. Layout Element (サイズ要求の伝播)
`Horizontal/VerticalLayoutGroup` の子要素に対して、自身が「最低限必要なサイズ」「理想のサイズ」「柔軟に広がる比率」を親グループに伝えるためのコンポーネント。

- **Min Size**: これ以上は絶対に縮まないサイズ
- **Preferred Size**: 空き容量があれば、ここまで広がりたい理想のサイズ
- **Flexible Size**: さらに余白がある場合、他の兄弟要素とどれくらいの比率で余白を奪い合うか

**YAML 出力例:**
```yaml
--- !u!114 &{fileID}
MonoBehaviour:
  m_EditorClassIdentifier: UnityEngine.UI::UnityEngine.UI.LayoutElement
  m_IgnoreLayout: 0
  m_MinWidth: -1    # -1は未指定
  m_MinHeight: 50
  m_PreferredWidth: 200
  m_PreferredHeight: -1
  m_FlexibleWidth: 1
  m_FlexibleHeight: -1
```

## 注意点
- GridLayoutGroup の子要素に LayoutElement を付けても機能しない。
- LayoutGroup 内では `RectTransform` の Position や SizeDelta はロックされ、YAML 上ではそれらの値が直接書き換えられて保存されることは少ない（実行時に計算される）。シーンを生成する場合は極力ダミー座標のまま LayoutGroup に委譲するのが望ましい。
