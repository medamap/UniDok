# 強制的なレイアウトリフレッシュ (ForceRebuildLayoutImmediate)

## 目的
uGUI の LayoutGroup や ContentSizeFitter はパフォーマンス最適化のために「ダーティフラグが立った次のフレームまたはレンダリング直前」に整列計算を行うが、これによって生じる「生成直後・アクティブ化直後の1フレームだけ表示がおかしくなる（サイズが0になる等）」バグへの対処法をドキュメント化する。

## 問題が起きやすいシチュエーション
- `Instantiate` や `AssetBundle.Load` で GameObject を生成・配置した直後に、スクリプトからサイズや座標を取得しようとした時。
- 非アクティブな UI パネルを `SetActive(true)` にした直後。
- スクロールビュー内で一気に子要素を追加・削除した直後にスクロール位置を調整したい時。

## 解決策: LayoutRebuilder.ForceRebuildLayoutImmediate()

Unity が裏でスケジュールしているレイアウト計算を、現在の処理のコンテキストで「直ちに（Immediate）」実行させる。

### C# スクリプト実装例

UIを表示するマネージャークラスや、子要素を追加した直後のメソッドで以下を呼び出す。

```csharp
using UnityEngine;
using UnityEngine.UI;

public class UIRefresher : MonoBehaviour
{
    [SerializeField] private RectTransform rootLayout;

    public void PopulateListAndRefresh()
    {
        // 1. リストの子要素を大量に追加する
        // ... (Instantiate etc.) ...

        // 2. このままだとサイズの再計算は次フレームになる。
        // すぐにスクロールバーを一番下に持っていきたいなどの場合、ここで行うと値が 0 で失敗する。

        // 3. 強制レイアウト再計算 (親ルートの RectTransform を渡す)
        LayoutRebuilder.ForceRebuildLayoutImmediate(rootLayout);

        // 4. 正確に計算された座標やサイズを利用する処理
        // ScrollRect.normalizedPosition = 0; など
    }
}
```

### 多重ネストでうまくいかない場合の回避策
たまに `ForceRebuildLayoutImmediate` を1回呼んだだけでは、子が LayoutGroup、その親も LayoutGroup というように3層以上に渡る計算が完全に伝播しきらないことがある。
その場合、**最深部の子要素から順に上に上がってリビルドをかける**など、複数ステップを踏む必要がある。

```csharp
// 末端をリビルド
LayoutRebuilder.ForceRebuildLayoutImmediate(childLayoutRect);
// その後に親ルートをリビルド
LayoutRebuilder.ForceRebuildLayoutImmediate(rootLayout);
```

または、コルーチンを使用して1フレーム待機させるアプローチ（次フレームで正しくなるのを待つ）も有効。

```csharp
using System.Collections;

public IEnumerator WaitAndAct()
{
    // 追加などの操作
    yield return new WaitForEndOfFrame();
    // ここなら確実に計算が終わっている
}
```

## 期待される差分・検証ポイント
- [ ] これは原則として実行時の API（C#コード）の制御となるため、直接 Scene `.unity` などの YAML ファイル構造として出力・管理されるものではない。
- [ ] プロジェクト自動構築基盤では、「これらのリフレッシュ処理をラップした自動コンポーネント」を事前にフレームワーク（`UniDok` のパッケージ内など）として用意しおくことで、CLI からアタッチするだけで機能するように設計するのが望ましい。
