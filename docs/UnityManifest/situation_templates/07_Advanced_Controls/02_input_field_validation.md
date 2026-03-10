# InputField のバリデーション (入力フォーマット制限)

## 目的
TextMeshProの `TMP_InputField` を用いて、プレイヤーにリアルタイムで「数字のみ」「英数字のみ」「特定の正規表現パターン」などを強要させ、不正な文字の入力を防ぐUIの構築。

## シナリオ
- プレイヤーの年齢を入力させるフォームがある。半角数字しか入力できず、最大3桁（0〜999）までしか受け付けない。
- メールアドレスの簡易フォーマットチェックを行い、非対応なら送信ボタンを押せないようにする。

## コンポーネントツリー
```
[Input Root] (TMP_InputField, Image背景)
 ├── [Text Area] (RectTransformクリップ用)
 │    ├── [Placeholder] (TextMeshProUGUI)
 │    └── [Text] (TextMeshProUGUI - 入力された文字の実体)
 ├── [Validation Text] (TextMeshProUGUI - エラーメッセージ表示用)
 └── [InputValidatorスクリプト]
```

## Unity 標準の設定パターン (バリデーション機能)

`TMP_InputField` には強力なパラメータがすでに備わっている。これを YAML からセットすることで多くのユースケースは網羅できる。

```yaml
MonoBehaviour:
  m_EditorClassIdentifier: Unity.TextMeshPro::TMPro.TMP_InputField
  m_CharacterLimit: 3 # 例：3文字まで
  m_ContentType: 2    # ContentType.IntegerNumber = 2
  m_LineType: 0       # 0: SingleLine, 1: MultiLineSubmit, 2: MultiLineNewline
```

### ContentType 一覧 (m_ContentType)
| Value | Enum Name | 説明 |
| :---: | :--- | :--- |
| 0 | Standard | 制限なし |
| 1 | Autocorrect | デバイスの自動補正が効く |
| 2 | IntegerNumber | 整数の数値のみ（マイナス含む） |
| 3 | DecimalNumber | 数値（小数含む） |
| 4 | Alphanumeric | 半角英数字のみ |
| 5 | Name | 単語の先頭を大文字化する |
| 6 | EmailAddress | アルファベット、数字、`@`, `.` などに制限。特殊キーボード呼び出し。 |
| 7 | Password | 入力文字を `*` で隠す |
| 8 | Pin | 数字のみのパスワード |
| 9 | Custom | (正規表現やスクリプトで全手動制御する) |

## C# または R3 を使った高度なカスタムバリデーション

「メールアドレスとして正しい形になっているか」「ひらがなのみか」など、`ContentType` で対応できない動的バリデーションは、値の変更イベントをキャッチして行う。

```csharp
using UnityEngine;
using TMPro;
using System.Text.RegularExpressions;

public class EmailValidator : MonoBehaviour
{
    [SerializeField] private TMP_InputField inputField;
    [SerializeField] private TextMeshProUGUI errorText;
    [SerializeField] private UnityEngine.UI.Button submitButton;

    // メールアドレスを判定する正規表現（簡易版）
    private const string mailPattern = @"^[^@\s]+@[^@\s]+\.[^@\s]+$";

    private void Awake()
    {
        errorText.text = "";
        submitButton.interactable = false;

        // 値が変更されるたびにイベント発行
        inputField.onValueChanged.AddListener(OnTextChanged);
    }

    private void OnTextChanged(string currentText)
    {
        if (string.IsNullOrEmpty(currentText))
        {
            errorText.text = "";
            submitButton.interactable = false;
            return;
        }

        bool isValid = Regex.IsMatch(currentText, mailPattern);

        if (isValid)
        {
            errorText.text = "";
            submitButton.interactable = true; // 送信可能
        }
        else
        {
            errorText.text = "無効なメールアドレスです";
            submitButton.interactable = false; // 送信不可
        }
    }
}
```

R3 を用いる場合は前述の通り `Throttle` 等と組み合わせて「入力をやめてから1秒後にバリデーション表示を書換える」といったリッチな挙動にすることも容易。
