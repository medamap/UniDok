# セーフエリア (Safe Area) への適応

## 目的
主にモバイル環境（iPhone のノッチ、Android のパンチホールカメラ、画面角の丸み）において、UI 要素がシステム領域に被って操作不能になったり見切れたりするのを防ぐため、`Screen.safeArea` の情報を元に Canvas 内のレイアウト領域（コンテナ）を動的に縮小するパターンの構成をドキュメント化する。

## シナリオ
- モバイル向けのビルド。
- ノッチがある端末でも、画面の重要なアクションボタンやヘッダーが隠れないようにしたい。
- 背景画像などは画面全体（ノッチの裏側まで）に広げたい。

## 基本アプローチ: SafeArea 領域用の RectTransform パネル
Canvas 全体をセーフエリアに合わせて縮小するのではなく、以下のように**背景層**と**セーフエリア層**を分けるのがベストプラクティス。

```
[Canvas] (全体に広がる)
 ├── [Background Area] (Stretch/Stretch: ノッチ裏まで広がるフルスクリーン背景画像等を配置)
 └── [SafeArea Container] (Stretch/Stretchで開始し、スクリプトで矩形を絞る)
      ├── [Header Container] (UIのヘッダー)
      ├── [Main Content] (UIのメイン)
      └── [Footer Buttons] (UIのフッター)
```
すべての操作用・情報表示用の UI は `[SafeArea Container]` の子要素として構築する。

## C# コントローラーの実装

Unity にはセーフエリアを自動で適用する標準の uGUI コンポーネントが存在しないため、必ずカスタムスクリプトを用いる。

```csharp
using UnityEngine;

[RequireComponent(typeof(RectTransform))]
public class SafeAreaHandler : MonoBehaviour
{
    private RectTransform rectTransform;
    private Rect lastSafeArea = Rect.zero;

    private void Awake()
    {
        rectTransform = GetComponent<RectTransform>();
        ApplySafeArea();
    }

    private void Update()
    {
        // 画面の回転や折りたたみスマホの展開などでセーフエリアが変わる可能性があるため監視
        if (Screen.safeArea != lastSafeArea)
        {
            ApplySafeArea();
        }
    }

    private void ApplySafeArea()
    {
        lastSafeArea = Screen.safeArea;
        
        // Screen.safeArea はピクセル単位の Rect。
        // これを Canvas の Anchor 比率 (0.0 ～ 1.0) に変換して適用する。
        Vector2 anchorMin = lastSafeArea.position;
        Vector2 anchorMax = lastSafeArea.position + lastSafeArea.size;
        
        anchorMin.x /= Screen.width;
        anchorMin.y /= Screen.height;
        anchorMax.x /= Screen.width;
        anchorMax.y /= Screen.height;

        // Anchor を書き換えることで、RectTransform が動的に凹む
        rectTransform.anchorMin = anchorMin;
        rectTransform.anchorMax = anchorMax;
    }
}
```

## YAML および CLI 構築時のポイント
- `[SafeArea Container]` は、初期状態では `m_AnchorMin: {x: 0, y: 0}`, `m_AnchorMax: {x: 1, y: 1}`, `m_SizeDelta: {x: 0, y: 0}` に設定しておく。
- そのオブジェクトに `SafeAreaHandler` スクリプトをアタッチする宣言 (`MonoBehaviour`) を追記するだけで、実行時に自動で端末にフィットするようになる。
- プロジェクト生成の際は、この「セーフエリア調整用スクリプトが常にアタッチされるコンテナプレハブ (`UIRoot.prefab` など)」を一つ用意し、全てそこから派生させるのが一般的なフレームワークの作り方となる。
