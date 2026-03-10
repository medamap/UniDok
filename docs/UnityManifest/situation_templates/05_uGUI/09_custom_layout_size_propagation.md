# 動的なテキストサイズの親要素への伝播とカスタム LayoutElement

## 目的
uGUI で `TextMeshProUGUI` の文字量に応じて親パネルのサイズを動的に変更させるなど、「内側の要素のサイズを外側に伝える」機能の限界と、それを補うためのカスタムスクリプトのアプローチを定義する。

## 問題点 (Unity 標準機能の限界)
`ContentSizeFitter` を親に付け、子要素の `LayoutElement` や Text の標準サイズに従わせるのが本来の手法だが、以下のような問題がしばしば起きる。

1. **TMP Text のサイズ変化（改行など）の1フレーム遅延**:
   親の `ContentSizeFitter` が呼ばれるタイミングと TMP がレンダリングのためにサイズを確定するタイミングのズレで、外枠のサイズが文字に追いつかなくなる。
2. **多重ネストの崩壊**:
   `[ScrollRect] -> [VerticalLayoutGroup (fit)] -> [HorizontalLayoutGroup (fit)] -> [TMP (fit)]` のように3段階以上 fit が連なると、サイズ計算が循環したり破綻したりする。

## 解決策: ILayoutElement を実装したカスタムコンポーネント
uGUI のレイアウトシステムから「この要素の推奨サイズはいくつであるべきか」を聞かれた際に、手動で計算した値を返すスクリプトを作成してアタッチするアプローチ。

### 1. TMP 文字サイズ伝播スクリプト例

**シナリオ:** 親オブジェクトの `PreferredHeight` を、子要素にある TMP Text の `preferredHeight` に強制的に合わせる。

```csharp
using UnityEngine;
using UnityEngine.UI;
using TMPro;

[ExecuteAlways]
[RequireComponent(typeof(RectTransform))]
public class SyncTextHeightToParent : MonoBehaviour, ILayoutElement
{
    [SerializeField] private TextMeshProUGUI targetText;
    [SerializeField] private float minHeight = 50f;
    [SerializeField] private float padding = 20f; // 上下のマージン余白

    // レイアウトシステムが Minimum Size を問い合わせてきたときの応答
    public float minWidth => -1;
    public float minHeight => this.minHeight;

    // レイアウトシステムが Preferred Size を問い合わせてきたときの応答
    public float preferredWidth => -1;
    public float preferredHeight
    {
        get
        {
            if (targetText == null) return this.minHeight;
            // TMP が自力で計算した「理想の高さ」 + 余白を親の推奨高さとする
            return Mathf.Max(targetText.preferredHeight + padding, this.minHeight);
        }
    }

    public float flexibleWidth => -1;
    public float flexibleHeight => -1;
    public int layoutPriority => 1; // ContentSizeFitter等より優先する場合は 1 以上
    
    // 値の変更を検知してレイアウトを強制再計算させる
    public void CalculateLayoutInputHorizontal() { }
    public void CalculateLayoutInputVertical() { }
}
```

### 2. YAML 上の構成（適用方法）
- [ ] 親オブジェクト（背景パネルなど）に上記の `SyncTextHeightToParent` コンポーネントを追加する。
- [ ] 同じオブジェクトに `ContentSizeFitter` を付け、`VerticalFit` を `PreferredSize` にする。
- [ ] 子の `TextMeshProUGUI` には `ContentSizeFitter` を付けないこと（親のカスタムスクリプトで高さを計算するため）。

**YAML 出力例:**
```yaml
--- !u!114 &{fileID}
MonoBehaviour:
  m_EditorClassIdentifier: Assembly-CSharp::SyncTextHeightToParent
  targetText: {fileID: (TMP TextのコンポーネントID)}
  minHeight: 50
  padding: 20
```

## 期待される差分・検証ポイント
- [ ] プロジェクト構築ツールで、このように特定のコンポーネントを追加する場合は `m_Script: {fileID: 11500000, guid: (対象スクリプトのGUID), type: 3}` に適切に差し替える処理が必要になること。
- [ ] C# スクリプトを事前にアセット（.cs）として配置・コンパイルしてから、シーンから GUID 参照するフローを確立させなければならない。
