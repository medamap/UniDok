# ポインター位置への動的コンテキスト（右クリック）メニュー

## 目的
Windows などのデスクトップUIに見られる「何かの上で右クリックした瞬間に、そのマウスカーソルの位置に開くメニュー」の構築方法と、画面外にはみ出させないための座標計算手法をドキュメント化する。

## シナリオ
- アイテムリストの特定要素を右クリック（スマートフォンでは長押し）する。
- 画面のクリックした場所に「使用する」「捨てる」「詳細」というメニュー項目が並んだ小さな縦長パネルが開く。
- 他の場所をクリックすると消える。

## コンポーネントツリー

```
[Main Canvas] (Screen Space - Overlay)
 ├── (各種UI群...)
 └── [Context Menu Canvas] (Zオーダー高めの一時レイヤ。別Canvasにするか最下部に配置)
      ├── [Background Blocker] (Image, Alpha=0。画面全体を覆う透明ボタン。クリックでメニューを閉じる)
      └── [Context Menu Root] (Image, VerticalLayoutGroup, ContentSizeFitter... 初期非アクティブ)
           ├── [Item List] (ItemButtonプレハブの生成先)
           └── (ContextMenuControllerスクリプト)
```

## 実装アプローチ

右クリックイベントは `IPointerClickHandler` の `PointerEventData.button` が `PointerEventData.InputButton.Right` かどうかで判別する。

### 1. トリガー側 (アイテム等にアタッチ)

```csharp
using UnityEngine;
using UnityEngine.EventSystems;

public class ContextMenuTrigger : MonoBehaviour, IPointerClickHandler
{
    public void OnPointerClick(PointerEventData eventData)
    {
        // 右クリック判定
        if (eventData.button == PointerEventData.InputButton.Right)
        {
            // ContextMenuController に「表示してくれ」と依頼し、メニューの中身も渡す
            string[] options = { "使用", "装備", "捨てる" };
            ContextMenuController.Instance.ShowMenu(options, eventData.position);
        }
    }
}
```

### 2. コントローラー側 (コンテキストメニュー自体)

メニューが画面外にはみ出さないように `ScreenPointToLocalPointInRectangle` で変換後、位置補正をかけるのがポイント。

```csharp
using UnityEngine;
using UnityEngine.UI;

public class ContextMenuController : MonoBehaviour
{
    public static ContextMenuController Instance { get; private set; }

    [SerializeField] private GameObject menuRoot;
    [SerializeField] private RectTransform menuRect;
    [SerializeField] private Canvas canvasRoot;
    [SerializeField] private Button backgroundBlocker; // 領域外タップ検知用

    private void Awake()
    {
        Instance = this;
        menuRoot.SetActive(false);
        backgroundBlocker.gameObject.SetActive(false);
        
        backgroundBlocker.onClick.AddListener(HideMenu);
    }

    public void ShowMenu(string[] options, Vector2 screenPosition)
    {
        // ... (ここに options を元にボタンを Instantiate する処理が入る) ...

        // レイアウトを即座に計算させ、正しい menuRect.rect.size を取得できるようにする
        LayoutRebuilder.ForceRebuildLayoutImmediate(menuRect);

        // 座標変換
        RectTransformUtility.ScreenPointToLocalPointInRectangle(
            canvasRoot.transform as RectTransform,
            screenPosition,
            canvasRoot.worldCamera,
            out Vector2 localPoint);

        // --- はみ出し防止補正 ---
        float menuWidth = menuRect.rect.width;
        float menuHeight = menuRect.rect.height;
        Rect canvasRect = (canvasRoot.transform as RectTransform).rect;

        // 右にはみ出す場合
        if (localPoint.x + menuWidth > canvasRect.xMax)
            localPoint.x = canvasRect.xMax - menuWidth;
        // 左にはみ出す場合 (Anchor設定に依存するが、Pivot=0,1 (左上) 前提)
        if (localPoint.x < canvasRect.xMin)
            localPoint.x = canvasRect.xMin;

        // 下にはみ出す場合 (Yは下がマイナス)
        if (localPoint.y - menuHeight < canvasRect.yMin)
            localPoint.y = canvasRect.yMin + menuHeight;
        // 上にはみ出す場合
        if (localPoint.y > canvasRect.yMax)
            localPoint.y = canvasRect.yMax;

        menuRect.anchoredPosition = localPoint;
        menuRoot.SetActive(true);
        backgroundBlocker.gameObject.SetActive(true);
    }

    public void HideMenu()
    {
        menuRoot.SetActive(false);
        backgroundBlocker.gameObject.SetActive(false);
    }
}
```

## 自動化 (YAML生成) における利点
- 全画面を覆う透明な Image ボタン（`Background Blocker`）を一枚敷くアプローチは、ダイアログ外をタップしたときのキャンセル処理として非常に汎用的。これと ContextMenu 本体をセットにしたプレハブを構築しておくことで、どの画面でも再利用可能になる。
