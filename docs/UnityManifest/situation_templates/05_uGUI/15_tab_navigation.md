# タブナビゲーションによるコンテンツの切り替え

## 目的
「設定画面」や「インベントリ」など、上部にいくつかタブ（ボタン）が並んでおり、それを押すことで下部のメインコンテンツエリアが切り替わるUI（Tabbed Navigation）の構築手順と構造をドキュメント化する。

## シナリオ
- 上部に3つのタブ（`[装備] [アイテム] [システム]`）が並んでいる。
- 選択されているタブはハイライト（アクティブ状態の見た目）になる。
- タブをクリックすると、下部の表示エリアが即座に対応する画面に切り替わる。
- シーンのアセットを不必要に大きくしないため、各タブのコンテンツは1つの `Canvas` 上に乗せ、表示非表示だけを切り替える。

## ヒエラルキー構成

```
[Tabbed Window Root] (Image 等で全体の背景)
 ├── [Tab Bar Area] (HorizontalLayoutGroup, 左上にAnchor固定)
 │    ├── [Tab Button 1 (Equip)] (Button, Image, Text)
 │    ├── [Tab Button 2 (Item)]
 │    └── [Tab Button 3 (System)]
 │
 └── [Content Area] (RectTransform: Stretch/StretchでTabエリアより下に敷き詰める)
      ├── [Equip Panel] (Image, Active=true)
      │    └── (装備画面の固有UI...)
      ├── [Item Panel] (Image, Active=false)
      │    └── (アイテムリストのUI...)
      └── [System Panel] (Image, Active=false)
           └── (システム設定のUI...)
```

## レイアウトのセオリー

1. **Tab Bar Area**:
   - `RectTransform`: `Anchor=(0, 1)`, `Pivot=(0, 1)`。高さを 60 など固定値にする。`Stretch` しない。
   - `HorizontalLayoutGroup`: `ChildForceExpandWidth=true` にすることで、ボタンの数に関わらず横幅いっぱいに等分される（CSSの `flex: 1` 相当）。
2. **Content Area**:
   - `RectTransform`: `AnchorMin=(0,0)`, `AnchorMax=(1,1)`（Stretch/Stretch）。
   - `Top` (上の余白) を `60` に設定する。これにより、タブエリアと決して被らない領域として機能する。
3. **Panels (Equip/Item/System)**:
   - 全て [Content Area] の子にする。
   - これらも全て `Stretch / Stretch` の `Top=0, Bottom=0, Left=0, Right=0` とする。

## C# コントローラー (タブ管理マネージャー)

```csharp
using UnityEngine;
using UnityEngine.UI;

public class TabManager : MonoBehaviour
{
    [System.Serializable]
    public class TabPair
    {
        public Button tabButton;
        public GameObject contentPanel;
        // （上級向け）アクティブ時の色や画像を切り替えたい場合はここに参照を追加
        // public Image tabBackground;
    }

    [SerializeField] private TabPair[] tabs;

    private void Start()
    {
        // 1. 各ボタンにイベントをバインド
        for (int i = 0; i < tabs.Length; i++)
        {
            int index = i; // クロージャ用キャプチャ
            tabs[i].tabButton.onClick.AddListener(() => OnTabSelected(index));
        }

        // 2. 初期状態（0番目のタブ）だけを開く
        if (tabs.Length > 0)
        {
            OnTabSelected(0);
        }
    }

    private void OnTabSelected(int selectedIndex)
    {
        for (int i = 0; i < tabs.Length; i++)
        {
            bool isActive = (i == selectedIndex);
            tabs[i].contentPanel.SetActive(isActive);

            // 見た目の変更 (例: Selectedならボタン非活性（押せないようにする）、色は ColorBlock 等で自動対応)
            tabs[i].tabButton.interactable = !isActive; 
        }
    }
}
```

## YAML ジェネレーション (UniDok) における生成のポイント
- タブとコンテンツの対応関係（`TabManager.tabs` 配列）を構築するため、YAML内の `MonoBehaviour` クラスシリアライザがネストされた配列オブジェクトの参照を正しく結ぶ必要がある。
- `Active=false` になるパネルも、生成時点ですべて同一ヒエラルキーにインスタンス化する必要がある。

```yaml
# 配列と複雑な構造体のシリアライズ例（概要）
  tabs:
  - tabButton: {fileID: (ButtonのID)}
    contentPanel: {fileID: (PanelのID)}
  - tabButton: {fileID: (ButtonのID)}
    contentPanel: {fileID: (PanelのID)}
```
