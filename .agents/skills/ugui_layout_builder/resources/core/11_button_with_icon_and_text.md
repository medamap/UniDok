# アイコンとテキストを持つ可変幅ボタンの構築

## 目的
uGUI でよくある「左にアイコン、右にテキスト」を持ちつつ、テキストの長さによってボタン全体の幅が自動的に伸び縮みする（あるいはその逆）パターンの構築方法と、YAML 上の構成をドキュメント化する。

## シナリオ
- アイコン画像とテキスト（TextMeshPro）を横並びに配置したい。
- ボタンの最小幅は決めておきつつ、テキストが長くなったらボタン自体も横に伸びるようにしたい。

## 必要なコンポーネント構成（ヒエラルキー）
```
[Button Root] (Image, Button, HorizontalLayoutGroup, ContentSizeFitter, LayoutElement)
 ├── [Icon] (Image, LayoutElement)
 └── [Text] (TextMeshProUGUI)
```

## 設定手順とパラメータ

### 1. Button Root (親オブジェクト)
背景画像と `Button` コンポーネントを持つルート要素。

- **Horizontal Layout Group**:
  - `Padding`: Left=10, Right=20, Top=10, Bottom=10 (アイコンとテキストの周囲の余白)
  - `Spacing`: 10 (アイコンとテキストの間隔)
  - `Child Alignment`: Middle Left
  - `Child Control Width / Height`: 両方チェックを入れる（親がサイズを制御する）
  - `Child Force Expand Width / Height`: 両方チェックを外す
- **Content Size Fitter**:
  - `Horizontal Fit`: Preferred Size (子要素の合計幅＋Paddingに合わせて自分自身の幅を変える)
  - `Vertical Fit`: Preferred Size (または最低サイズの固定でも可)
- **Layout Element** (オプション: 最低サイズの保証用):
  - `Min Width`: 150 (テキストが短くても、最低150pxの幅は確保する)

### 2. Icon (子オブジェクト 1)
アイコン画像を表示する要素。

- `Image` コンポーネントにアトラスやスプライトを設定。
- **Layout Element**:
  - `Min Width` / `Min Height`: 40 / 40 (アイコンサイズを固定する)
  - `Preferred Width` / `Preferred Height`: 40 / 40
  - *※LayoutGroup 支配下にあるため、RectTransform の Width/Height ではなく LayoutElement で自己主張させる。*

### 3. Text (子オブジェクト 2)
文字を表示する要素。

- `TextMeshProUGUI` コンポーネント。
- TMP自体が文字量から自動的に `Preferred Width/Height` を計算し、親の `HorizontalLayoutGroup` に伝える。
- *※文字が折り返してほしくない場合は、TMPの Text Wrapping を `Disable` にする。*

## 期待される YAML での差分や構造的特徴
- `Button Root` の `RectTransform` は `SizeDelta` が書き込まれていても、実行時に `ContentSizeFitter` によって上書きされる。
- 各子ノードの `RectTransform` は座標情報を持たず（0,0のまま）、すべて `HorizontalLayoutGroup` の計算に委ねられている状態が正しい。
- CLI・スクリプト類からこのボタンのテキストを変えるだけで、自動的に親のサイズも連動する。
