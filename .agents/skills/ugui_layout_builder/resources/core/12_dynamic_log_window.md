# 動的ログテキストエリア (最大N行保持) の構築

## 目的
RPGのバトルログやシステムメッセージのように、次々とテキストが追加され、スクロール可能だが、メモリ・パフォーマンス保護のために過去50行を超えると古いものから自動で消去される UI の構築方法をドキュメント化する。

## シナリオ
- 最新のログが常に追加される（下に追加されるか、上に追加されるか）。
- スクロールビューで過去のログを見返せる。
- N行（例: 50行）を超過したら古いログオブジェクトを破棄（DOMの削減）する。

## 必要なコンポーネント構成
```
[Scroll View] (ScrollRect, Image)
 └── [Viewport] (Mask, Image)
      └── [Content] (RectTransform, VerticalLayoutGroup, ContentSizeFitter)
           ├── [LogTextItem 1] (TextMeshProUGUI, LayoutElement)
           ├── [LogTextItem 2]
           ...
```
*※単一のめちゃくちゃ長い Text コンポーネントを使い回す手法もあるが、折り返し計算が重くなるため、1行（または1ブロック）ごとに別々の GameObject に分けるアプローチがモダン。*

## 設定手順とパラメータ

### 1. Scroll View & Content
- `ScrollRect` は `Vertical` のみ有効化。
- `Content` の `RectTransform`:
  - 最新のものが一番下に追加されていく場合：`Pivot` は `(0, 0)`（左下隅）、`Anchor` は `Bottom` `Stretch`。
  - 最新のものが一番上に追加されていく場合：`Pivot` は `(0, 1)`（左上隅）、`Anchor` は `Top` `Stretch`。
- `Content` に `VerticalLayoutGroup` と `ContentSizeFitter` をアタッチ（詳細は `03_responsive_scrollview_autolayout.md` を参照）。

### 2. LogTextItem (1行のプレハブ)
- `TextMeshProUGUI` で表示。
- 文字が複数行に折り返した場合に備え、`ContentSizeFitter` は付けず、TMP の標準機能（文字量からの PreferredHeight の算出）をそのまま親（Content の LayoutGroup）に伝えさせる。

### 3. コントローラースクリプト (C# 実装例)
CLI から生成する際に、このフレームワークとなるスクリプト要素を `.cs` として事前定義しておく。

```csharp
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using TMPro;

public class DynamicLogWindow : MonoBehaviour
{
    [SerializeField] private ScrollRect scrollRect;
    [SerializeField] private RectTransform contentTransform;
    [SerializeField] private GameObject logItemPrefab;
    [SerializeField] private int maxLogLines = 50;

    private Queue<GameObject> logItems = new Queue<GameObject>();

    public void AddLog(string message)
    {
        // 1. 新しいログアイテムを生成
        GameObject newItem = Instantiate(logItemPrefab, contentTransform);
        newItem.GetComponent<TextMeshProUGUI>().text = message;
        logItems.Enqueue(newItem);

        // 2. 最大行数を超えたら一番古いものを削除
        if (logItems.Count > maxLogLines)
        {
            GameObject oldest = logItems.Dequeue();
            Destroy(oldest);
        }

        // 3. 自動スクロール（一番下へ）※次フレームでの遅延適用を避けるため強制リビルド
        Canvas.ForceUpdateCanvases();
        scrollRect.verticalNormalizedPosition = 0f;
    }
}
```

## 自動化 (YAML生成) に向けた課題
- この構造は**「実行時に動的に動作する」**仕組みであるため、初期の Scene/Prefab YAML はあくまで「空の Content とコントローラースクリプト」のみを定義することになる。
- プレハブオブジェクトへのGUIDの参照関係の構築がYAMLジェネレータ（UniDok）のメインタスクとなる。
  - スクリプトの `logItemPrefab` フィールドに、事前作成した `LogTextItem.prefab` の GUID/fileID を注入する。
