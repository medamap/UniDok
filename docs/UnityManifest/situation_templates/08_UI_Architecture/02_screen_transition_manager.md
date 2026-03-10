# フレキシブルな画面遷移マネージャー（Screen Transition）と値の受け渡し

## 目的
単なる Scene の切り替えやアクティブ反転だけでなく、
1. 次の画面を開く前にフェードアニメーション等の準備を待機する (UniTask 連携など)。
2. A画面からB画面へ行くとき、B画面に対して「初期化パラメータ」を渡す。
3. B画面が完了してA画面に戻るとき、Bにいる最中に入力された「結果 (Result)」を非同期に返す。
といった、堅牢でリッチな画面ナビゲーションを実現する。

## シナリオ (非同期ナビゲーション)
- タイトル画面がある。
- `NavigationManager.NavigateTo<InventoryScreen>(userId)` を呼び出す。
- （暗転エフェクトが走る）
- 画面がインベントリに切り替わる。
- インベントリを閉じたとき、選ばれたアイテムの ID を非同期（`await` ベース）で受け取る。

## インターフェースの設計

C# では、各スクリーン (画面のルートコンポーネント) が共通のインターフェースを持つように定義する。

### 1. View インターフェース (IScreenView)
（※UniTask等を導入している前提。コルーチンでも代用可能だが記述が長くなる。）

```csharp
using Cysharp.Threading.Tasks;
using UnityEngine;

// すべての画面ルートに継承させるベースクラス
public abstract class BaseScreen : MonoBehaviour
{
    // これ呼ばれてから表示される（データ受け取り用）
    public virtual UniTask InitializeAsync(object parameter = null) 
    {
        return UniTask.CompletedTask;
    }

    // インアニメーション (フェードイン等)
    public virtual UniTask OnShowAsync()
    {
        gameObject.SetActive(true);
        return UniTask.CompletedTask;
    }

    // アウトアニメーション (フェードアウト等)
    public virtual UniTask OnHideAsync()
    {
        gameObject.SetActive(false);
        return UniTask.CompletedTask;
    }
}
```

### 2. Result を返すための特定の画面

```csharp
public class ItemSelectScreen : BaseScreen
{
    private UniTaskCompletionSource<int> resultSource;

    // パラメータとして初期メッセージ等を受け取る
    public override UniTask InitializeAsync(object parameter)
    {
        string message = parameter as string ?? "アイテムを選択してください";
        // ... (UIに文字をセットするなど) ...
        return UniTask.CompletedTask;
    }

    // この画面を開く処理の戻り値として、IDを待機させる
    public UniTask<int> WaitForResultAsync()
    {
        resultSource = new UniTaskCompletionSource<int>();
        return resultSource.Task;
    }

    // アイテムボタンが押されたとき等に呼ばれる
    public void OnItemSelected(int itemId)
    {
        // 結果を確定して、待機している呼び出し元に値を返す
        resultSource?.TrySetResult(itemId);
    }
}
```

### 3. Navigation Manager (遷移制御のコア)

```csharp
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using UnityEngine;

public class NavigationManager : MonoBehaviour
{
    public static NavigationManager Instance { get; private set; }

    [SerializeField] private BaseScreen[] registeredScreens; // 事前に登録された画面プレハブ/インスタンスの配列
    
    private BaseScreen currentScreen;

    private void Awake()
    {
        Instance = this;
        // 最初は全て非表示にしておくなど
    }

    // AからBへ遷移する一連の非同期フロー
    public async UniTask NavigateToAsync<T>(object param = null) where T : BaseScreen
    {
        T nextScreen = GetScreen<T>();
        if (nextScreen == null || nextScreen == currentScreen) return;

        // 1. 【A画面の退場アニメーション】
        if (currentScreen != null)
        {
            await currentScreen.OnHideAsync();
        }

        // 2. 【B画面の裏側での初期化 (データロードなど)】
        await nextScreen.InitializeAsync(param);

        currentScreen = nextScreen;

        // 3. 【B画面の入場アニメーション】
        await nextScreen.OnShowAsync();
    }

    private T GetScreen<T>() where T : BaseScreen
    {
        foreach (var screen in registeredScreens)
        {
            if (screen is T target) return target;
        }
        return null;
    }
}
```

## 利用例（クライアント側の呼び出し方）
これらを組み合わせることで、以下のように非常に可読性の高い画面制御が可能になる。

```csharp
public async UniTask StartItemSelectionFlow()
{
    // アイテム選択画面に遷移しつつ、パラメータを渡す
    await NavigationManager.Instance.NavigateToAsync<ItemSelectScreen>("武器を選んでね");

    // その画面の中でアイテムが選ばれるまで "await" (待機) する
    var screen = FindObjectOfType<ItemSelectScreen>();
    int selectedItemId = await screen.WaitForResultAsync();

    // 選ばれたら、元の画面（Main）に戻る
    await NavigationManager.Instance.NavigateToAsync<MainScreen>();

    Debug.Log($"選ばれたアイテム: {selectedItemId}");
}
```

## 自動化生成 (YAMLレベル) における構造との親和性
- 複数の画面を大量の `Canvas` に分けるのか、一つの `Canvas` 内の `Panel` 群にするのかという論争があるが、**このアプローチでは各画面が `BaseScreen` としてインターフェース化されているため、どちらでも実装を全く変更せずに動作する。**
- Unity生成フレームワーク (UniDok 等) の仕事は、これら `BaseScreen` サブクラスを Scene 上に展開し、`NavigationManager` の `registeredScreens` 配列（YAML）にその `fileID` たちを突っ込むことに特化される。
