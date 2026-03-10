# グループ分けされたメニューパネル群の構築

## 目的
設定画面やアイテムリストなど、「カテゴリ A」「カテゴリ B」のように複数のパネルが上から順に並び、それぞれのパネルの中にさらに複数のボタン（Horizontal Grid など）が並ぶような「再帰的 LayoutGroup 構造」をドキュメント化する。

## シナリオ
- 全体にスクロールが効く大きなメニュー画面を構成する。
- 画面内には複数の「セクション」があり、それぞれに見出し（タイトル）がある。
- セクションの中には複数の設定項目（例えばON/OFFトグルなど）が並ぶ。
- 特定のセクションを動的に開閉（折りたたみ）できるようにしたい。

## コンポーネントツリー (階層構造)

```
[Scroll View]
 └── [Viewport]
      └── [Content] (VerticalLayoutGroup, ContentSizeFitter)
           ├── [Section A Root] (VerticalLayoutGroup, LayoutElement, ContentSizeFitter)
           │    ├── [Section Title A] (TMP Text)
           │    ├── [Button Row 1] (HorizontalLayoutGroup, LayoutElement)
           │    │    ├── [Setting Button A-1]
           │    │    └── [Setting Button A-2]
           │    └── [Button Row 2]
           ├── [Section B Root]
           │    ├── [Section Title B]
           │    └── [Grid Content] (GridLayoutGroup, LayoutElement)
           │         ├── [Item 1]
           │         ├── [Item 2]
           │         ...
```

## 各ノードの詳細設定

### 1. Root Content (親)
全体を並べるスクロール領域のコンテント。
- **VerticalLayoutGroup**: `Padding` は適宜。`Spacing` を 30〜50 取ってセクション同士を開ける。
- **ContentSizeFitter**: 横は依存（未設定）、縦は `Preferred Size`。

### 2. Section Root (子レベル1)
各カテゴリの大枠。
- **VerticalLayoutGroup**: ここにも付ける。「タイトル」と「中身」を縦に並べるため。`Spacing` は 10 など狭め。
- **ContentSizeFitter**: **ここが重要**。ここにも `Preferred Size`（高さ）をつけることで、中身の要素が非表示になったときに、このセクション自体の高さもゼロになり、親の `Root Content` に「詰まる」ように連動する。

### 3. Grid Content または Button Row (孫レベル2)
設定項目群を一括管理する親。
- **GridLayoutGroup** または **HorizontalLayoutGroup**: 項目数や目的に応じて使い分ける。
- **LayoutElement** (オプショナル): 
  - メニュー折りたたみ機能（アコーディオン）を実装したい場合、このノードの `gameObject.SetActive(false)` をコードから呼べば、上記の `ContentSizeFitter` の連鎖により自然と「セクションのタイトルだけ表示されて、その下にある別のセクションが上にスライドしてくる」挙動となる。

## よくある YAML 記述パターン上の罠

このような多重ネストの `LayoutGroup` 構造は Unity 標準でもよく使われるが、**YAML からシーンを自動構築する際には、意図せず `RectTransform.m_SizeDelta` や `m_AnchoredPosition` に非ゼロのキャッシュ値が書き込まれていると、初回起動時にレイアウトが崩れる原因になる**。

必ずこれら全ての子要素は、
```yaml
  m_AnchorMin: {x: 0, y: 0} # (*) LayoutGroup に支配されるため何でもよいが0を推奨
  m_AnchorMax: {x: 0, y: 0} # (*)
  m_AnchoredPosition: {x: 0, y: 0}
  m_SizeDelta: {x: 0, y: 0}
```
と初期化されたクリーンな状態の GameObject 配列として展開し、レイアウト計算のすべてを `Fit` 類のコンポーネントに委譲すること！

## コントローラースクリプト (アコーディオン開閉)
```csharp
using UnityEngine;
using UnityEngine.UI;

public class SectionAccordion : MonoBehaviour
{
    [SerializeField] private GameObject contentToHide;
    [SerializeField] private Button toggleButton;

    private void Start()
    {
        toggleButton.onClick.AddListener(ToggleState);
    }

    private void ToggleState()
    {
        // アクティブ状態を反転
        bool isActive = !contentToHide.activeSelf;
        contentToHide.SetActive(isActive);
        
        // 階層が深い場合は確実なリフレッシュが必要
        Canvas.ForceUpdateCanvases();
        var rootFitter = GetComponentInParent<ContentSizeFitter>();
        if(rootFitter != null)
            LayoutRebuilder.ForceRebuildLayoutImmediate(rootFitter.GetComponent<RectTransform>());
    }
}
```
