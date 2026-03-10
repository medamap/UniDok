# Dropdown (プルダウンメニュー) のカスタム

## 目的
解像度変更や設定選択などに使われる `TMP_Dropdown` の標準の構成と、その「クリック時に自動生成されるリスト (`Template`)」の振る舞いを理解し、YAML 上でどう保持されているかをドキュメント化する。

## シナリオ
- ボタンをクリックすると、下にリストがニョキッと生える。
- リスト項目から1つを選ぶと、選択された値が本体のラベルに反映され、リストが閉じる。

## コンポーネントツリー (初期状態)

```
[Dropdown Root] (TMP_Dropdown, Image)
 ├── [Label] (TextMeshProUGUI)
 ├── [Arrow] (Image - ▼アイコン)
 └── [Template] (Toggle, Image, ScrollRect - 初期非表示)
      ├── [Viewport] (Mask, Image)
      │    └── [Content] (RectTransform, ToggleGroup)
      │         └── [Item] (Toggle, Image)
      │              ├── [Item Background] (Image)
      │              ├── [Item Checkmark] (Image)
      │              └── [Item Label] (TextMeshProUGUI)
      └── [Scrollbar] (Scrollbar)
```

## 設定のポイントと YAML 出力時の特徴

### 1. TMP_Dropdown のプロパティ
Dropdown コンポーネントは、自分自身を構成する各種の参照先コンポーネントを記憶している。

```yaml
--- !u!114 &{fileID}
MonoBehaviour:
  m_EditorClassIdentifier: Unity.TextMeshPro::TMPro.TMP_Dropdown
  m_CaptionText: {fileID: (Labelのテキストコンポーネント)}
  m_CaptionImage: {fileID: 0} # アイコン機能を使う場合
  m_ItemText: {fileID: (Template内のItem Label)}
  m_ItemImage: {fileID: 0}
  m_Value: 0          # 現在の選択インデックス
  m_Options:
    m_Options:
    - m_Text: Option A
      m_Image: {fileID: 0}
    - m_Text: Option B
      m_Image: {fileID: 0}
  m_OnValueChanged:
    m_PersistentCalls:
      m_Calls: []
  m_Template: {fileID: (TemplateのRectTransform)}
```

### 2. Template ノードの隠し機能
`Template` は常に `m_IsActive: 0` (実行時非表示) になっている。
Dropdown をクリックした瞬間に、Unity はこの `Template` をベースにして Canvas の最前面に新しい `Dropdown List` オブジェクトを `Instantiate` し、`m_Options` の数だけ `[Item]` を複製する。

### YAML ジェネレーションにおける注意
- `Template` 配下の構造は非常に複雑で、多数のコンポーネント（ScrollRect, Toggle, Text など）が絡み合っている。
- 一から完全に手書きで `.unity` や `.prefab` 上の YAML テーブルとして生成するのは至難の業。
- **解決策**: UniDok のようなシステムでは、「標準の Dropdown の構造を完全に持った BasePrefab」を事前にアセットとして用意しておき、実行時に Instantiate してインスペクタで設定を注入するか、プレハブの `m_Options` リストだけを CLI や YAML 上書きで書き換える（Prefab Override）アプローチが最も安全。
