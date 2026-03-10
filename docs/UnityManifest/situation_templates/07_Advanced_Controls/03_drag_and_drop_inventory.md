# インベントリUIにおけるドラッグ＆ドロップ (EventSystems)

## 目的
アイテムアイコンを掴み、別のスロットの上に落としたときにアイテムが移動・入れ替わるような「ドラッグ＆ドロップ (D&D)」の実装パターンをドキュメント化する。マウスはもちろんタッチデバイスでも同じように動作する。

## シナリオ
- 「スロット (Slot)」と呼ばれる複数の枠がある。
- スロットの中に「アイテム画像 (ItemUI)」が1つだけ置かれている。
- アイテム画像をドラッグすると、元のスロットから離れてマウスに追従する。
- 別のスロットの上でドロップすると、そのスロットの子要素として入り、移動が完了する。
- もしドロップ先のスロットに既に別のアイテムがあった場合は、互いの位置が入れ替わる。

## コンポーネント構造

```
[Inventory Canvas] (Graphic Raycaster)
 ├── [Grid Area] (GridLayoutGroup)
 │    ├── [Slot A] (Image, ItemSlotスクリプト, HorizontalLayoutGroup等※)
 │    │    └── [Item UI (Sword)] (Image, DraggableItemスクリプト)
 │    ├── [Slot B] (Image, ItemSlotスクリプト)
 │    └── [Slot C] (Image, ItemSlotスクリプト)
 │         └── [Item UI (Shield)]
 └── [Drag Overlay Canvas] (Zオーダーが高い別Canvas。ドラッグ中の一時退避用)
```
※ `Slot` に LayoutGroup（または ContentSizeFitter）をつけておくと、UIをスロットの子にした瞬間に勝手に枠内にスナップして中央揃え等になるため、座標計算の手間が省ける。

## 実装アプローチ

uGUI のポインターイベントインターフェース `IBeginDragHandler`, `IDragHandler`, `IEndDragHandler`, `IDropHandler` を活用する。

### 1. ドラッグされる側アイテム (DraggableItem.cs)

```csharp
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

[RequireComponent(typeof(Image))]
public class DraggableItem : MonoBehaviour, IBeginDragHandler, IDragHandler, IEndDragHandler
{
    public Transform originalParent;
    private RectTransform rectTransform;
    private CanvasGroup canvasGroup;
    public Transform dragOverlayCanvas; // 画面最前面にする一時レイヤ

    private void Awake()
    {
        rectTransform = GetComponent<RectTransform>();
        
        // CanvasGroup がないと、ドラッグ中に自分自身がレイキャストを遮ってしまい、
        // 下にあるスロットの OnDrop が発火しなくなる
        canvasGroup = GetComponent<CanvasGroup>();
        if (canvasGroup == null) canvasGroup = gameObject.AddComponent<CanvasGroup>();
    }

    public void OnBeginDrag(PointerEventData eventData)
    {
        originalParent = transform.parent;
        // ドラッグ中は最前面の Canvas に移動させ、背面に隠れないようにする
        transform.SetParent(dragOverlayCanvas);
        
        // Raycast ブロックを解除 (下のスロットがイベントを受け取れるように)
        canvasGroup.blocksRaycasts = false;
    }

    public void OnDrag(PointerEventData eventData)
    {
        // マウス座標に追従
        rectTransform.position = eventData.position;
    }

    public void OnEndDrag(PointerEventData eventData)
    {
        // いったん元の親に戻す (スロット側が何も受け取らなかった場合のフェイルセーフ)
        transform.SetParent(originalParent);
        // ※正確には、Slot側が OnDrop 処理を受け取った場合、
        // Slot側で新たな SetParent が呼ばれ、上書きされる。

        // Raycast ブロックを復元
        canvasGroup.blocksRaycasts = true;
    }
}
```

### 2. ドロップを受け取る側スロット (ItemSlot.cs)

```csharp
using UnityEngine;
using UnityEngine.EventSystems;

public class ItemSlot : MonoBehaviour, IDropHandler
{
    public void OnDrop(PointerEventData eventData)
    {
        // ドロップされたものを取得
        GameObject droppedObj = eventData.pointerDrag;
        if (droppedObj == null) return;

        DraggableItem item = droppedObj.GetComponent<DraggableItem>();
        if (item != null)
        {
            // --- 入れ替えロジックが必要な場合 ---
            // もしこのスロットに既に別の子(アイテム)がいたら、その子の親を、ドロップ元アイテムの元の親に設定して入れ替える
            if (transform.childCount > 0)
            {
                Transform currentChild = transform.GetChild(0);
                currentChild.SetParent(item.originalParent);
            }
            // ------------------------------------

            // ドロップされたアイテムの新しい「元の親」を自分自身に更新
            item.originalParent = this.transform;
            
            // 自分(スロット)の子にする (LayoutGroupが付いていれば自動で整列)
            droppedObj.transform.SetParent(this.transform);
        }
    }
}
```

## 自動化 (YAML生成) でのポイント
- 動的性が強い機能であるため、各スロットアイテムの状態（どこに何が入っているか）を YAML エディタ側で静的に配置する必要はない。ビルド後の初期化フェーズで、C#（Model層等）が持つ「所持アイテム一覧」のデータを元に、該当のスロットへ `ItemUI` のプレハブを `Instantiate` していくのが正しい設計。
- **レイキャストのブロック制御** (`canvasGroup.blocksRaycasts = false`) を忘れるという罠が非常に多いため、必ず仕組みとして取り入れておくこと。
