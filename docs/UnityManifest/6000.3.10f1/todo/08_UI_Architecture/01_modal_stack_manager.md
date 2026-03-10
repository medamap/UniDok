# LIFO 形式の複数モーダルスタック管理システム

## 目的
1段階のダイアログだけでなく、「アイテム詳細」→「捨てる？」→「本当に捨てる？」といったように、ダイアログが連続して呼び出されて重なるケースにおいて、常に一番上 (Top) のダイアログだけが入力・操作を受け付け、閉じたときに1つ前のダイアログに正しく制御が戻る安全なスタック型ウィンドウマネージャーを構築する。

## シナリオ
- モーダル A を開く（背後の画面は操作不能になる）。
- モーダル A の上のボタンを押して、モーダル B が開く（モーダル A も操作不能になる）。
- モーダル B で Cancel を押すと B が消え、再び A が操作可能になる。
- 物理ゲームパッドの「キャンセルボタン」を押すと、常に「一番手前のモーダル」から順に閉じていく。

## 構成の全体像
```
[Global Canvas]
 ├── [Main Screens]
 │    ├── [Home Screen]
 │    └── [Inventory Screen]
 │
 └── [Modal Layer Canvas] (Canvas の SortOrder を高くする)
      ├── [Background Blocker] (Image 黒半透明 Alpha=0.6, Button - 領域外クリック検知用)
      │
      ├── [Modal Container A] (Instantiate されたダイアログ)
      ├── [Modal Container B] (Instantiate されたダイアログ)
      └── ...
```
Manager は C# の `Stack<GameObject>` を内部に持ち、最新のものを常に監視する。

## 実装アプローチ

```csharp
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;

public class ModalStackManager : MonoBehaviour
{
    public static ModalStackManager Instance { get; private set; }

    [SerializeField] private Canvas modalCanvas;
    [SerializeField] private Button backgroundBlocker; // 一番下敷きの黒幕
    [SerializeField] private GameObject defaultModalPrefab; // 汎用のものであれば

    // 現在表示されているモーダル群のスタック (LIFO = 最後に入ったものが最初に出る)
    private Stack<GameObject> activeModals = new Stack<GameObject>();

    private void Awake()
    {
        Instance = this;
        backgroundBlocker.gameObject.SetActive(false);
        backgroundBlocker.onClick.AddListener(CloseTopModal); // 背景クリックで手前を閉じる
    }

    private void Update()
    {
        // ゲームパッドやキーボードの「キャンセル」処理
        if (Input.GetButtonDown("Cancel") && activeModals.Count > 0)
        {
            CloseTopModal();
        }
    }

    // 新たにモーダルを生成して一番手前に開く
    public GameObject OpenModal(GameObject customPrefab = null)
    {
        // 黒幕は常に背景に敷く
        if (activeModals.Count == 0)
        {
            backgroundBlocker.gameObject.SetActive(true);
        }

        GameObject prefabToUse = customPrefab != null ? customPrefab : defaultModalPrefab;

        // モーダルレイヤーの下（最新のZオーダー位置）にインスタンス化
        GameObject newModal = Instantiate(prefabToUse, modalCanvas.transform);
        
        // Zオーダーの正しい調整 (最後尾に持ってくることで手前に描画させる)
        newModal.transform.SetAsLastSibling();

        // 前のモーダルが存在するなら、それの Raycast を切るか、GraphicRaycaster をオフにして操作できなくする
        if (activeModals.Count > 0)
        {
            SetModalInteractable(activeModals.Peek(), false);
        }

        activeModals.Push(newModal);
        return newModal;
    }

    // 一番手前のモーダルを閉じる
    public void CloseTopModal()
    {
        if (activeModals.Count == 0) return;

        GameObject topModal = activeModals.Pop();
        Destroy(topModal); // (またはプールに返す)

        // ひとつ前のモーダルを操作可能に復帰
        if (activeModals.Count > 0)
        {
            GameObject prevModal = activeModals.Peek();
            SetModalInteractable(prevModal, true);
        }
        else
        {
            // 全て閉じ終わったら黒幕も消す
            backgroundBlocker.gameObject.SetActive(false);
        }
    }

    // 補助メソッド：モーダル単位での操作ブロック
    private void SetModalInteractable(GameObject modal, bool isInteractable)
    {
        CanvasGroup group = modal.GetComponent<CanvasGroup>();
        if (group != null)
        {
            group.interactable = isInteractable;
            group.blocksRaycasts = isInteractable; // (設計次第。見た目はそのまま操作だけ防ぐ等)
        }
    }
}
```

## アーキテクチャと自動化の考察
- このように「レイヤー管理専用の Canvas」と Manager を分けることで、Unity の `SetAsLastSibling()`（一番下の子にする＝最前面描画）という強力な描画順制御が使える。
- これもシーンごとに個別に作るべきではなく、一度作成したら YAML テンプレートとしてグローバルな（またはDontDestroyOnLoadに置かれる）Core アーキテクチャの一部に組み込むのが望ましい。
