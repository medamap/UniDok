# 使い回せるモーダルダイアログ (Popup Modal Dialog)

## 目的
「よろしいですか？ [Yes/No]」のような確認ダイアログを、シーンごとに別々に作るのではなく、プレハブから動的に呼び出してコールバックで結果を受け取る「単一モーダルシステム」の構築手法をドキュメント化する。

## シナリオ
- モーダル用のプレハブ（画面全体を覆う半透明黒背景＋中央ダイアログボックス）がある。
- C# スクリプトから `ModalManager.Show("削除しますか", OnYesClicked, OnNoClicked)` のように1行で呼び出せる。
- 最前面（Zソートで一番上）に強制表示される。

## 必要なヒエラルキーとコンポーネント
```
[Global Canvas] (Sort Order: 100 など、通常 UI よりも高く設定する)
 └── [ModalManager] (C# Manager object)
      └── [Modal Prefab / Template] (非表示で待機させず、生成するか常駐させる)
           ├── [Dark Overlay] (Button - 画面全体を覆う黒半透明。クリックで外領域キャンセル用)
           └── [Dialog Box] (Image - ダイアログの実体)
                ├── [Title Text]
                ├── [Message Text]
                ├── [Yes Button]
                └── [No Button]
```

## スクリプト実装 (マネージャー)

モーダル処理では、C# の `System.Action` デリゲートを利用したコールバック方式が最もシンプル。

```csharp
using System;
using UnityEngine;
using TMPro;
using UnityEngine.UI;

public class ModalManager : MonoBehaviour
{
    public static ModalManager Instance { get; private set; }

    [SerializeField] private GameObject modalRoot;
    [SerializeField] private TextMeshProUGUI titleText;
    [SerializeField] private TextMeshProUGUI messageText;
    [SerializeField] private Button yesButton;
    [SerializeField] private Button noButton;

    private Action onYesCallback;
    private Action onNoCallback;

    private void Awake()
    {
        Instance = this;
        modalRoot.SetActive(false);

        // リスナーのバインド
        yesButton.onClick.AddListener(OnYesClicked);
        noButton.onClick.AddListener(OnNoClicked);
    }

    public void Show(string title, string message, Action onYes, Action onNo = null)
    {
        titleText.text = title;
        messageText.text = message;
        onYesCallback = onYes;
        onNoCallback = onNo;

        // Noボタンの表示制御
        noButton.gameObject.SetActive(onNo != null);

        modalRoot.SetActive(true);
        // Popupアニメーションなどを追加する場合もここ
    }

    private void OnYesClicked()
    {
        modalRoot.SetActive(false);
        onYesCallback?.Invoke();
    }

    private void OnNoClicked()
    {
        modalRoot.SetActive(false);
        onNoCallback?.Invoke();
    }
}
```

## 実運用および YAML 的観点
- UIは「状態」を持つため、複数モーダルが連続表示されるような高度なアプリでは **キュー (Queue)** を管理し、前のモーダルが閉じてから次のモーダルを出すようなスタック管理が必要になる。
- CLI ベース（UniDok）でプロジェクトを自動構築する場合、各シーンに別々の Canvas を置くのではなく、最初に `SceneManager` に乗るような **Boot（初期化）シーン** や `DontDestroyOnLoad` を駆使し、このような `ModalManager` をグローバルに永続化させる設計パターン（シングルページアプリケーションのような構成）を作るのが望ましい。
