# XR / ゲームパッド向けの UI フォーカスルーティング設定

## 目的
マウスやタッチスクリーンによる直接ポインターインタラクションだけでなく、コントローラーの方向キー（D-Pad）によるフォーカス移動や、XR（VR/AR）環境などのレイキャストポインターでの操作をサポートする前提の UI ナビゲーションおよび EventSystem 設定をドキュメント化する。

## シナリオ
- モバイル(タッチ) と PC(キーボード/パッド) の両方で動くUI。
- 左に行くボタンを押したら左のアイコンがフォーカスされる。
- メニューを開いた瞬間に、最初のボタンに自動的にフォーカスが当たる。

## 構成と設定ポイント

### 1. `EventSystem` コンポーネントの設定
Unity には `EventSystem` と `StandaloneInputModule` (または InputSystem を使用しているなら `InputSystemUIInputModule`) が必要。

- これが無いと、キーボードやコントローラーの Submit(決定) キャッチが機能しない。
- Input System v2 を使っている場合は、適切に `ActionsAsset` がマッピングされているかを必ず確認。

### 2. UI要素（Selectable）の `Navigation` 設定
uGUIの `Button` や `Toggle` などの `Selectable` コンポーネントには `m_Navigation` プロパティが存在する。

```yaml
  m_Navigation:
    m_Mode: 3           # 0: None, 1: Horizontal, 2: Vertical, 3: Automatic, 4: Explicit
    m_WrapAround: 0     # 画面端に到達したときループするか
    m_SelectOnUp: {fileID: 0}
    m_SelectOnDown: {fileID: 0}
    m_SelectOnLeft: {fileID: 0}
    m_SelectOnRight: {fileID: 0}
```

- 基本的には `Automatic (3)` にしておけば、配置されている座標から Unity が勝手に上下左右の対象を推測して移動経路を作ってくれる。
- 完全にカスタムコントロール（インベントリからサイドバーに移動するなど）を行いたい場合は `Explicit (4)` にし、参照 (`fileID`) をガチガチに設定する。

### 3. 初期フォーカスの強制設定
ゲームパッド仕様においては「メニューが開いたとき、誰もフォーカスされていないと十字キーが反応しない」という致命的な問題が起こる。スクリプトで必ず `Select()` を直後にフックする。

```csharp
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;

public class InitialFocusSetter : MonoBehaviour
{
    [SerializeField] private Selectable firstSelected;

    private void OnEnable()
    {
        // 画面がアクティブになった際、少し待って（または直ちに）フォーカスを当てる
        if (firstSelected != null)
        {
            firstSelected.Select();
            if (EventSystem.current != null)
            {
                EventSystem.current.SetSelectedGameObject(firstSelected.gameObject);
            }
        }
    }
}
```

## XR / Raycast における注意点
- 3D 空間に UI を置く場合 (`Canvas RenderMode = World Space`)
- `Canvas` に付いている `Graphic Raycaster` に加え、XR Interaction Toolkit などの仕様に合わせた `TrackedDeviceGraphicRaycaster` 等の差し替えが必要になる場合がある。
- このため、YAML 生成ツールとしては「PC向けビルドの Canvas プレハブ」と「XR 向けビルドの Canvas プレハブ」を環境によって切り替える構成が必要。
