# 隠しノード（テンプレート）からの動的リスト項目の生成

## 目的
リストUI（インベントリ、リーダーボードなど）において、アイテムを動的に増減させる際、外部の `Prefab` を参照させるのではなく「同一シーン内（または Panel リエラルキー内）に非表示で置いてあるテンプレートノード」を複製してリストを構築するパターンのドキュメント。

## シナリオ
- リストの要素そのものが巨大なアセット（Prefab化すべきもの）ではない、ちょっとしたUIのリスト。
- デザイナーがシーンを見ながら直接テンプレートの見た目を調整できるようにしたい。
- 実行時にそのテンプレートを複製 (`Instantiate`) して中身を埋め、元のテンプレート自身は常に非表示。

## ヒエラルキー構成
```
[List Window]
 ├── [Header]
 └── [Scroll View]
      └── [Viewport]
           └── [Content] (VerticalLayoutGroup, ContentSizeFitter)
                ├── [Template Item] (Active=False または CanvasGroup.alpha=0 などの隠蔽)
                │    ├── [Icon]
                │    ├── [Label]
                │    └── [Button]
                │ (実行時にここ以下に Clone された Item1, 2, 3... が並ぶ)
```

## テンプレートの隠蔽方法 (選択肢)
1. **`GameObject.SetActive(false)`:** 
   - 最も簡単。ただし `Instantiate` した瞬間に子も `SetActive(false)` の状態になるため、コード側で `Clone.SetActive(true)` する必要がある。
   - Unityの UI Layout 計算コストがかからないため最適。
2. **`CanvasGroup` の `Alpha=0`, `Interactable=false`, `BlocksRaycasts=false`:**
   - 透明なだけで存在している扱い。LayoutGroup がそれの余白を計算してしまうため、リストの最初に非表示の隙間ができる（非推奨）。
3. **`LayoutElement` の `IgnoreLayout=true` + `CanvasGroup` で透明化:**
   - 隙間は開かないが、SetActive の方が遥かにシンプルで軽量。

## スクリプト実装例

```csharp
using UnityEngine;
using TMPro;
using UnityEngine.UI;

public class DynamicListBuilder : MonoBehaviour
{
    [SerializeField] private RectTransform contentRoot;
    [SerializeField] private GameObject templateItem;

    private void Start()
    {
        // 開発中にエディタで確認するためにオンになっていた場合に備え、念のた初期状態をオフに
        templateItem.SetActive(false); 
    }

    public void RenderList(string[] items)
    {
        // 既存の動的生成アイテムを破棄（テンプレート自体は Destroy しないように注意）
        foreach (Transform child in contentRoot)
        {
            if (child.gameObject != templateItem)
            {
                Destroy(child.gameObject);
            }
        }

        // 新しいアイテムを生成
        foreach (var itemName in items)
        {
            GameObject clone = Instantiate(templateItem, contentRoot);
            clone.SetActive(true); // テンプレートが非表示なので表示する
            
            // Text などを取得して設定
            var textComp = clone.GetComponentInChildren<TextMeshProUGUI>();
            if (textComp != null) textComp.text = itemName;
        }
    }
}
```

## YAML ジェネレータ (UniDok) における生成

この手法の最大の利点は、**Prefab GUID を解決する依存関係を YAML 外に持ち出す必要がない** こと。
シーンファイル (あるいは Window の入れ子プレハブ) 内の一つのローカル ID (`fileID`) として解決できるため、CLI や宣言的構成における自動生成が非常にシンプルになる。

**YAML 上の特徴:**
- スクリプトコンポーネントの `templateItem` に対して、同じ YAML 内に展開されている `GameObject` の `fileID` をポインタとして刺すだけ。
- `m_IsActive: 0` の `GameObject` を一つ用意するのみ。
