# ツールチップの表示 (マウスホバー連動)

## 目的
PCゲームやモバイルの長押しでよく使われる、UI要素上にポインタが乗ったときに説明テキスト（ツールチップ）をポップアップさせる仕組みをドキュメント化する。

## シナリオ
- アイテムスロットやアイコンの上にマウスカーソルが乗る。
- 数十ミリ秒後に、カーソルの付近（または固定位置）に詳細テキスト枠が表示される。
- カーソルが外れると消える。
- 画面端ではみ出さないようにツールチップの表示位置が補正される。

## 必要なコンポーネント構成
```
[Hoverable Item] (Image 等の描画要素, HoverEventTriggerスクリプト)

[Tooltip Window] (画面最前面の Canvas に配置, デフォルトは非表示)
 ├── (Image 等の背景)
 ├── [Text] (TextMeshProUGUI)
 └── (TooltipControllerスクリプト)
```

## スクリプト実装のアプローチ

uGUI のイベントシステム（`IPointerEnterHandler`, `IPointerExitHandler`）を利用してマウスの出入りを検知する。

### 1. トリガー側 (アイテム等の各要素にアタッチ)

```csharp
using UnityEngine;
using UnityEngine.EventSystems;

public class TooltipTrigger : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler
{
    [TextArea(2, 5)]
    [SerializeField] private string tooltipMessage;

    public void OnPointerEnter(PointerEventData eventData)
    {
        // ツールチップマネージャーへ表示を指示
        TooltipManager.Instance.ShowMessage(tooltipMessage, eventData.position);
    }

    public void OnPointerExit(PointerEventData eventData)
    {
        // ツールチップ非表示
        TooltipManager.Instance.Hide();
    }
}
```

### 2. マネージャー側 (Tooltip Window の制御)

```csharp
using UnityEngine;
using TMPro;
using UnityEngine.UI;

public class TooltipManager : MonoBehaviour
{
    public static TooltipManager Instance { get; private set; }

    [SerializeField] private RectTransform tooltipRect;
    [SerializeField] private TextMeshProUGUI tooltipText;
    [SerializeField] private Canvas rootCanvas;
    [SerializeField] private Vector2 offset = new Vector2(10f, -10f);

    private void Awake()
    {
        Instance = this;
        Hide();
    }

    public void ShowMessage(string message, Vector2 screenPosition)
    {
        tooltipText.text = message;
        
        // 必要な場合、ContentSizeFitter のために強制リフレッシュ
        LayoutRebuilder.ForceRebuildLayoutImmediate(tooltipRect);
        
        SetPosition(screenPosition);
        gameObject.SetActive(true);
    }

    public void Hide()
    {
        gameObject.SetActive(false);
    }

    private void SetPosition(Vector2 screenPosition)
    {
        // ScreenSpace-Overlay などの場合の簡易的な座標変換
        RectTransformUtility.ScreenPointToLocalPointInRectangle(
            rootCanvas.transform as RectTransform,
            screenPosition,
            rootCanvas.worldCamera,
            out Vector2 localPoint);

        // オフセットを足して位置をセットする
        tooltipRect.anchoredPosition = localPoint + offset;

        // 【発展】画面外にはみ出さないよう Rect の境界チェックを行う処理がここに入る
    }
}
```

## 自動化 (YAML生成) におけるポイント
- 対象のアイテムプレハブには `TooltipTrigger` コンポーネントのみを付与し、文字列としての `tooltipMessage` をパースした JSON やデータから注入できればよい。
- `TooltipManager` 全体は、グローバルな UI Canvas プレハブの一部として独立して定義・ロードさせる構造が良い。（各ウィンドウ内に別々に持つとZ順（描画順）が重複するため）
