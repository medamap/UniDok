# プログレスバー・スライダーの構築

## 目的
HPバー、ロード画面のインジケーター、音量や設定値の調整など、1Dの数値を視覚化・操作するための標準UI（Sliderコンポーネントの応用）の構成をドキュメント化する。

## シナリオA: スライダー (ユーザー操作可能)
- 音量調整など、つまみ（Handle）をドラッグして数値を変更する。
- 変更された値は イベント（`onValueChanged`）経由でスクリプトに伝達される。

## シナリオB: プログレスバー (表示専用)
- HPゲージやロードゲージ。
- つまみ（Handle）は存在せず、ゲージ（Fill）の長さだけが変わる。
- ユーザー操作は受け付けない（`Interactable = false`）。

## ヒエラルキー構造

どちらも基本構成は同じだが、プログレスバーの場合は `Handle Slide Area` を削除する。

```
[Slider Root] (Slider コンポーネント)
 ├── [Background] (Image - ゲージの背景, 灰色など)
 ├── [Fill Area] (RectTransform - 満タン時の最大領域)
 │    └── [Fill] (Image - 伸縮するゲージ本体, 緑色など)
 └── [Handle Slide Area] (RectTransform - つまみの移動領域。プログレスバーでは不要)
      └── [Handle] (Image - つまみの画像)
```

## 設定と YAML の特徴

### 1. Slider コンポーネント
- `m_Interactable: 1`（操作可能にするか。表示専用なら 0）
- `m_Transition: 1`（カラー変更等のアニメーション）
- `m_Navigation: ...`（コントローラー用ナビゲーション）
- `m_Direction: 0`（0: Left To Right, 1: Right To Left, 2: Bottom To Top, 3: Top To Bottom）
- `m_MinValue: 0`, `m_MaxValue: 1`
- `m_WholeNumbers: 0`（1にすると整数のみ扱える=段階的スライダーになる）
- `m_Value: 0.5`（現在の値）
- `m_FillRect`, `m_HandleRect` にそれぞれ子要素の RectTransform の fileID を指定。

```yaml
--- !u!114 &{fileID}
MonoBehaviour:
  m_EditorClassIdentifier: UnityEngine.UI::UnityEngine.UI.Slider
  m_Interactable: 1
  m_Direction: 0
  m_MinValue: 0
  m_MaxValue: 100
  m_WholeNumbers: 1
  m_Value: 50
  m_FillRect: {fileID: (FillのRectTransform)}
  m_HandleRect: {fileID: (HandleのRectTransform)}
```

### 2. Fill Area と Fill の関係
- `Fill Area`: スライダー自身の左右の余白をクリップするための定義領域。（例: 左に 5px, 右に 15px の Padding を取るなど）
- `Fill`: **非常に特殊な振る舞いをする**。Slider スクリプトが内部でこの `Fill` の `RectTransform` を直接弄り、`AnchorMin.x` と `AnchorMax.x` の値（0〜1）を現在値に応じて強制的に書き換えることでゲージの伸び縮みを表現する。

### 3. Image の Filled モードとの違い
- `Image` コンポーネント自体の `ImageType = Filled` を使う方法（円形ゲージなどに使われる）もある。
- HPバーのような単純な直線的なゲージであれば、`Image` の Filled モードを使って `fillAmount` を直接スクリプトから 0〜1 で操作する方が、Slider コンポーネントを置くよりも構成がシンプルで軽量になることも多い。

```csharp
// Image(Filled) を使った軽量なHPバーの構築例
using UnityEngine;
using UnityEngine.UI;

public class HealthBar : MonoBehaviour
{
    [SerializeField] private Image fillImage; // ImageType=Filled に設定されていること
    
    public void SetHealth(float current, float max)
    {
        fillImage.fillAmount = current / max;
    }
}
```
