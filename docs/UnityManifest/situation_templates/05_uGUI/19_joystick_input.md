# バーチャルジョイスティック (On-Screen Stick)

## 目的
モバイルゲーム向けのバーチャルパッド（ジョイスティック）を、標準の uGUI 機能とシンプルなイベントハンドラーを組み合わせて構築するアプローチ。

## シナリオ
- 画面の左下に透明なタッチ領域がある。
- タップするとスティックの中心（背景枠）が現れるか、固定配置されている。
- 指をスライドすると、中の「ノブ（つまみ）」が枠内で中心から一定の距離まで追従する。
- 指を離すとノブが中心に戻り、入力系に `(0,0)` の Vector2 を返す。

## コンポーネントツリー
```
[Joystick Area] (イベントを受け取る透明なImage等。画面全体か半分に設定)
 └── [Stick Background] (Image - 例: 半透明の円)
      └── [Stick Handle] (Image - 例: 白い丸、ノブ)
           └── (OnScreenStick スクリプト)
```

## スクリプト実装のアプローチ

uGUIの `IDragHandler`, `IPointerDownHandler`, `IPointerUpHandler` を使ってノブを直接動かす。
*(Unityの新しい InputSystem の `On-Screen Stick` コンポーネントを使うこともできるが、独自の見た目制御のために自作するパターンも多い)*

```csharp
using UnityEngine;
using UnityEngine.EventSystems;

public class VirtualJoystick : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
{
    [SerializeField] private RectTransform handleRect; // [Stick Handle]
    [SerializeField] private RectTransform backgroundRect; // [Stick Background]
    [SerializeField] private float maxRadius = 100f;

    // 現在の入力値（-1.0 〜 1.0）
    public Vector2 InputValue { get; private set; } = Vector2.zero;

    public void OnPointerDown(PointerEventData eventData)
    {
        OnDrag(eventData);
    }

    public void OnDrag(PointerEventData eventData)
    {
        Vector2 position;
        // 背景Rectの中心座標系に変換
        RectTransformUtility.ScreenPointToLocalPointInRectangle(
            backgroundRect,
            eventData.position,
            eventData.pressEventCamera,
            out position);

        // 最大半径でクランプ
        position = Vector2.ClampMagnitude(position, maxRadius);

        // ノブを移動させる
        handleRect.anchoredPosition = position;

        // 正規化した入力値を更新 (-1.0f から 1.0f の範囲)
        InputValue = position / maxRadius;
    }

    public void OnPointerUp(PointerEventData eventData)
    {
        // 離したら中心に戻す
        InputValue = Vector2.zero;
        handleRect.anchoredPosition = Vector2.zero;
    }
}
```

## YAML および CLI 構築時のポイント
- イベントを受け取るためには、親要素に `Image` コンポーネント（Alpha が 0 の無色透明でも可）がアタッチされている必要がある。画像がないと Raycast Target にならない。
- ノブ (`handleRect`) は背景 (`backgroundRect`) の中心にアンカーされているべき (`AnchorMin=(0.5,0.5)`, `AnchorMax=(0.5,0.5)`)。
- 完全に機能させるためには、シーンに必ず `EventSystem` GameObjectが一つ存在している必要がある。
