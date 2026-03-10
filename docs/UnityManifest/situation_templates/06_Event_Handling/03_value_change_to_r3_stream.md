# Slider/Input の値の変化と R3 を用いたリアクティブストリーム

## 目的
`Slider`, `InputField`, `Toggle` などの値をイベントコールバックではなく、リアクティブアーキテクチャ（`R3` / Rx）としてストリームに変換して結合（マージ・フィルタ等）し、ロジックへ流し込むパターンを定義する。

## シナリオ
- 音量スライダーがある。
- スライダーをドラッグしている間、値はガンガン変わるが、ゲームエンジンに適用するのは「ドラッグを止めてから0.5秒後（Throttle/Debounce）」にしたい（例：設定ファイルの頻繁な書き込み防止）。
- または、文字入力フォームで値が変更されるたびに自動保存したいが、リアルタイム同期の負荷を減らすために一定時間まとめる。

## 実装アプローチ (R3連携)

UniRx や R3（新しい C# のリアクティブ拡張）は、Unity 標準の `UnityEvent<T>` に `.AsObservable()` を生やす拡張を提供しているケースが多い（またはそれ自体のラッパーを書く）。

### C# スクリプト実装例

```csharp
using UnityEngine;
using UnityEngine.UI;
using TMPro;
using R3;     // Rx
using System;

public class SettingsReactiveBinder : MonoBehaviour
{
    [SerializeField] private Slider volumeSlider;
    [SerializeField] private TMP_InputField nameInput;

    private void Start()
    {
        // 1. Sliderの変更を Subscribe
        // ※ R3 においては UnityEvent に対するファクトリがあるか、自分で包む必要がある
        Observable.FromEvent<float>(
            h => volumeSlider.onValueChanged.AddListener(h),
            h => volumeSlider.onValueChanged.RemoveListener(h)
        )
        .Debounce(TimeSpan.FromSeconds(0.5)) // 値の変更が0.5秒止まったら下流へ流す
        .Subscribe(volume => 
        {
            ApplyVolumeToSystem(volume);
        })
        .AddTo(this); // オブジェクト破棄時に自動Dispose

        // 2. InputFieldの文字変更を Subscribe
        Observable.FromEvent<string>(
            h => nameInput.onValueChanged.AddListener(h),
            h => nameInput.onValueChanged.RemoveListener(h)
        )
        .Where(text => text.Length > 2) // 名前が3文字以上入力されている場合のみ
        .ThrottleLast(TimeSpan.FromSeconds(1)) // 1秒間に1回だけサーバーに同期する
        .Subscribe(text =>
        {
            SyncNameWithServer(text);
        })
        .AddTo(this);
    }

    private void ApplyVolumeToSystem(float volume)
    {
        Debug.Log($"Saving volume settings to disk: {volume}");
    }

    private void SyncNameWithServer(string name)
    {
        Debug.Log($"Network call to save name: {name}");
    }
}
```

## アーキテクチャ視点でのメリット (UniDok での生成)
- `Slider.onValueChanged` イベントに Unityエディタ側（YAML側）で直接メソッドをバインドした場合、どのオブジェクトのどのメソッドが呼ばれるかの依存ツリーを手動保持し続ける必要があり、ビルドエラーを起こしやすい。
- この「R3バインダースクリプト」を一つルートにアタッチし、C# のパースや IDE のリファクタリング機能が効く領域（コード）でイベントハンドリングを行うことで、**UI の YAML アセットは純粋な見た目と構造に特化（Viewレイヤ）させ、C# ロジックへの接着剤（Presenter/ViewModel レイヤ）を分断できる**。
