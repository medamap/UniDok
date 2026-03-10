# ポインター状態の柔軟なビジュアライザー

## 目的
uGUI 標準の `Selectable` (Button 等) にある `Transition` (Color Tint / Sprite Swap / Animation) は、「1つの画像の切り替え」しかサポートしておらず、複雑なUI（たとえば「ホバー時にアイコンが飛び出し、ラベルの色が変わり、背景にパーティクルが出る」など）を一つのコンポーネントで実現できない。
そこで、Pointer の様々な状態 (Normal, Hover, Pressed, Selected, Disabled) にフックして柔軟にビジュアルを変化させるための拡張ハンドルの実装パターンを定義する。

## シナリオ
- マウスがUIに乗った (Hover) ときに、専用の SE が鳴り、背景画像の透明度が上がり、文字が大きくなる。
- マウスダウン (Pressed) のときに画像が沈み込むアニメーションをする。
- 複数の要素の `Graphic` に同時にエフェクトをかけたい。

## コンポーネントツリー (例)
```
[Custom Button] (Button, PointerStateVisualizer)
 ├── [Background Image]
 ├── [Icon]
 └── [Text]
```
`Button` 自体の `Transition` は **None** にしておく。

## 実装アプローチ

`EventSystems` のインターフェースを利用して手動でインタラクション状態を監視するか、状態変化用の `UnityEvent` をインスペクタ上に露出させる。

### C# スクリプト実装例

```csharp
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.EventSystems;

[RequireComponent(typeof(RectTransform))]
public class PointerStateVisualizer : MonoBehaviour, 
    IPointerEnterHandler, IPointerExitHandler, IPointerDownHandler, IPointerUpHandler
{
    // R3 を導入している場合は UnityEvent ではなく Observable にする事も可能だが、
    // デザイナーとの協業や YAML レベルでの構築を考えると UnityEvent が取り回しやすい。
    
    [Header("Visual State Events")]
    public UnityEvent OnHoverEnter;
    public UnityEvent OnHoverExit;
    public UnityEvent OnPressed;
    public UnityEvent OnReleased;

    private bool isHovered = false;

    public void OnPointerEnter(PointerEventData eventData)
    {
        isHovered = true;
        OnHoverEnter?.Invoke();
    }

    public void OnPointerExit(PointerEventData eventData)
    {
        isHovered = false;
        OnHoverExit?.Invoke();
    }

    public void OnPointerDown(PointerEventData eventData)
    {
        OnPressed?.Invoke();
    }

    public void OnPointerUp(PointerEventData eventData)
    {
        OnReleased?.Invoke();
        if (isHovered)
        {
            // Hover中に離された＝クリックとみなせる場合の再起用等
            OnHoverEnter?.Invoke(); // PressedからHoverに戻る
        }
    }
}
```

## YAML ジェネレーションでの運用と課題

この `UnityEvent` はインスペクタで設定すると、YAML 上では以下のように複雑に展開される。

```yaml
  OnHoverEnter:
    m_PersistentCalls:
      m_Calls:
      - m_Target: {fileID: (TextのID)}
        m_MethodName: set_color
        m_Mode: 0 # Void等の場合。プロパティなら特別だが、基本メソッドコールが無難
      - m_Target: {fileID: (AnimatorのID)}
        m_MethodName: Play
        m_StringArgument: "HoverAnimation" ... etc
```

### 解決策 (ベストプラクティス)
インスペクタ上の `UnityEvent` は非常にブラックボックス化しやすく脆いため、自動構築フレームワークを使う場合は以下のどちらかのアプローチを推奨する。

1. **Animator によるステートマシン化:**
   - 昔ながらの `Transition: Animation` をオンにし、`Animator` をアタッチしておく。
   - Hover時に `Normal` -> `Highlighted` のトリガーが勝手にパラメーターに落ちてくるので、アニメーションクリップ側で「文字色」や「背景色」を同時にキーフレームで変更する仕様（スクリプト不要）。
2. **専用 Tween コンポーネントへのデリゲート (DOTween 等):**
   - 上記の `PointerStateVisualizer` から C# カスタムイベントを発行するのではなく、C# 内部にハードコード（あるいは設定クラス化）された Tween 処理を走らせる。
   - これにより、YAML は「`PointerStateVisualizer` がアタッチされているだけ」というきれいな状態を保ち、振る舞い（エフェクト）はコード側で一元管理できる。
