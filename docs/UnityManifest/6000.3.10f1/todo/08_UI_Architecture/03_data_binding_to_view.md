# UI データバインディング (MVP/MVVM パターン) の構築アプローチ

## 目的
uGUI は標準でデータバインディング機能（変数が変わったらUIも自動で変わる仕組み）をサポートしていない。
UI要素 (`Text`, `Slider`, `Toggle` など) と C# のデータクラス (Model) をいかに疎結合に同期させるかについて、UniRx / R3 あるいは単純な MVP パターンを使った C# ベースのアプローチをドキュメント化する。

## シナリオ
- 『プレイヤー情報』データクラス（HP, 名前, コイン数）が存在する。
- プレイヤーがダメージを受けたら、HP 変数が減る。
- **UI側には「HP を減らせ」というメソッド命令を送らなくても**、HP バーが自動で減り、数値を表示する Text が自動で更新される。

## アプローチの比較

### 1. MVP (Model-View-Presenter) パターン (標準 C# イベント)

最もシンプルで、外部ライブラリを必要としない。

- **Model**: データの実体（HPなどの変数と、変更を通知する C# `event` を持つ）。
- **View**: uGUI の参照を持つ MonoBehaviour（これ自身はロジックを持たず、関数で Text 等を書き換えるだけ）。
- **Presenter**: Model と View の両方を知っており、Model のイベントを購読して View を操作する。

```csharp
// --- Model (データ) ---
public class PlayerModel
{
    private int hp;
    public int HP
    {
        get => hp;
        set
        {
            if (hp == value) return;
            hp = value;
            OnHpChanged?.Invoke(hp); // 変更を通知
        }
    }
    public event System.Action<int> OnHpChanged;
}

// --- View (uGUIの器) ---
using UnityEngine;
using TMPro;
using UnityEngine.UI;

public class PlayerStatusView : MonoBehaviour
{
    [SerializeField] private TextMeshProUGUI hpText;
    [SerializeField] private Slider hpSlider;

    // View には『描画するだけ』の機能を持たせる
    public void RenderHP(int currentHp, int maxHp)
    {
        hpText.text = $"{currentHp} / {maxHp}";
        hpSlider.value = (float)currentHp / maxHp;
    }
}

// --- Presenter (接着剤) ---
public class PlayerStatusPresenter : MonoBehaviour
{
    [SerializeField] private PlayerStatusView view;
    private PlayerModel model;

    public void Initialize(PlayerModel playerModel)
    {
        this.model = playerModel;
        
        // Model の変更イベントを購読して、View を更新する処理を紐付ける
        this.model.OnHpChanged += HandleHpChanged;
        
        // 初期状態の反映
        HandleHpChanged(this.model.HP);
    }

    private void HandleHpChanged(int newHp)
    {
        view.RenderHP(newHp, 100); // 100は仮のMAX
    }

    private void OnDestroy()
    {
        // リーク防止のため必ず解除する
        if (model != null) model.OnHpChanged -= HandleHpChanged;
    }
}
```

### 2. MVVM (Model-View-ViewModel) パターンと ReactiveProperty (R3 / UniRx)

ViewModel が `ReactiveProperty<T>` (変更監視可能プロパティ) を持ち、View が直接そのプロパティを監視 (Subscribe) する。コード量が激減し、破棄時のリーク管理が `AddTo(this)` 等で簡単になる。

```csharp
// --- ViewModel (監視可能な状態の保持) ---
using R3;

public class PlayerViewModel
{
    // ReactiveProperty が値と変更通知イベントを両方兼ね備える
    public ReactiveProperty<int> HP { get; } = new ReactiveProperty<int>(100);
}

// --- View (UIへのバインディング) ---
using UnityEngine;
using TMPro;
using UnityEngine.UI;
using R3;

public class PlayerStatusViewBinding : MonoBehaviour
{
    [SerializeField] private TextMeshProUGUI hpText;
    [SerializeField] private Slider hpSlider;

    public void Bind(PlayerViewModel viewModel)
    {
        int maxHp = 100;

        // ViewModelの監視対象(HP)に対する Subscribe (変更があったら中身が呼ばれる)
        viewModel.HP.Subscribe(currentHp =>
        {
            hpText.text = $"{currentHp} / {maxHp}";
            hpSlider.value = (float)currentHp / maxHp;
        })
        .AddTo(this); // Viewオブジェクトが破棄されたら自動で Subscribe を解除
    }
}
```

## 自動化 (YAML生成) におけるベストプラクティス
- UniDok を用いた宣言型 UI 構築において、「どこに DataBinding スクリプトを付けるべきか」は重要なアーキテクチャ判断。
- Viewプレハブ (`PlayerStatusView.prefab`) の Root に一つ Presenter (または Binder) スクリプトをアタッチする**だけ**にし、他のすべての uGUI コンポーネントには一切のイベント紐付け（`m_OnValueChange` 等）を保存させないこと。
- これにより、「UI の見た目用のアセット構築」と「C# ロジックの構築」が完全に独立し、YAML 側は純粋な DOM（HTML）の機能にのみ集中できる。
