# アイコン等の画像をリスト表示できるカスタム Dropdown

## 目的
標準の Dropdown はテキスト（Label）と、特定の1つの画像（Image）しか Option としてサポートしない。
「各行にアイコン画像＋国旗画像＋テキスト」など、複雑な独自のレイアウトを持つ Dropdown メニューを構築する仕組みをドキュメント化する。

## シナリオ
- 言語選択メニュー（例：🇯🇵 日本語、🇺🇸 English）。
- 各選択肢には、国旗のアイコンと、言語名がセットで表示されている。
- 開いたリスト内でもその見た目が維持され、選択後のメインラベルにもその両方が反映される。

## コンポーネントツリー (拡張された構造)

標準の Dropdown をベースにしつつ、自身で定義したクラスでラップ、または Template 内の Item の構造をリッチ化する。

```
[Custom Dropdown Root] (TMP_Dropdown)
 ├── [Header Area] (HorizontalLayoutGroup)
 │    ├── [Main Flag Image] (Image)
 │    └── [Main Label] (TextMeshProUGUI)
 ├── [Arrow]
 └── [Template] (Toggle, ScrollRect - 初期非表示)
      ├── [Viewport]
      │    └── [Content] (ToggleGroup)
      │         └── [Item] (Toggle, HorizontalLayoutGroup)
      │              ├── [Item Background]
      │              ├── [Item Checkmark]
      │              ├── [Item Flag Image] (Image ★ここを追加)
      │              └── [Item Label] (TextMeshProUGUI)
      └── [Scrollbar]
```

## 設定のポイントと C# による制御

実は、`TMP_Dropdown.OptionData` には標準で `string text` と `Sprite image` が1つずつ用意されている。
そのため、「テキスト1と画像1」のシンプルな構成であれば、`m_ItemImage` の参照を Template 内の `[Item Flag Image]` に繋ぐだけで、Unity 標準の機能の範囲で画像付きのドロップダウンを作ることができる。

**標準機能での対応 (YAML):**

```yaml
MonoBehaviour:
  m_EditorClassIdentifier: Unity.TextMeshPro::TMPro.TMP_Dropdown
  m_CaptionImage: {fileID: (Header Area 内の Main Flag Image の ID)}
  m_ItemImage: {fileID: (Template 内の Item Flag Image の ID)}
  m_Options:
    m_Options:
    - m_Text: "日本語"
      m_Image: {fileID: (日本の国旗スプライトのID)}
    - m_Text: "English"
      m_Image: {fileID: (アメリカの国旗スプライトのID)}
```
上記のように設定するだけで、標準の Dropdown の動作（クリックしたアイテムの Text と Image を Main にコピーし、リスト展開時にはそれぞれの情報を Item コピーに流し込む）が働く。

## さらに高度なカスタム（複数テキストやパラメーターの追加）が必要な場合

単純な「画像1つ＋テキスト1つ」では足りない場合、`TMP_Dropdown` を継承して自作クラスを作る。

```csharp
using UnityEngine;
using TMPro;
using System.Collections.Generic;

// OptionData を拡張する
[System.Serializable]
public class AdvancedOptionData : TMP_Dropdown.OptionData
{
    public string subText;
    public Color themeColor;
}

// Dropdown 本体を拡張する
public class AdvancedDropdown : TMP_Dropdown
{
    // 追加のパラメーターを反映するための UI 要素 (Main側)
    [SerializeField] private TextMeshProUGUI captionSubText;

    // ※標準の m_Options を隠蔽して独自リストを持たせるケースが多いが表示等のオーバーライド難易度は高め
    // 初学者の場合は無理に継承せず、Standard Dropdown の OnValueChanged イベントを購読し、
    // 選ばれた index を基に「別に持っているデータリスト」から取得して Header のUIを描画し直す方が安全。

    protected override void Start()
    {
        base.Start();
        onValueChanged.AddListener(OnDropdownChanged);
    }

    private void OnDropdownChanged(int index)
    {
        // 外部のデータマネージャー等から追加情報を引いてきて、本体部分のUIに反映するロジック
    }
}
```

## 自動化生成における罠
`TMP_Dropdown` を含むプレハブの YAML 構造は非常にネストが深いため、ゼロからの生成は絶対に推奨されない。
「ItemFlag付きの Dropdown プレハブ」を一つ `Assets/Resources` 等に置いておき、ビルド前に YAML 書き換えで `m_Options` の配列（国名や言語のパスなど）だけをいじってシーンに `Instantiate` し直す使い方が最も安定する。
