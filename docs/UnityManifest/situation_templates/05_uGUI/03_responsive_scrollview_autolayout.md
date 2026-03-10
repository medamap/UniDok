# スクロールビューに VerticalLayoutGroup + ContentSizeFitter で自動追従リストを作る

## 目的
**どの解像度・アスペクト比でも正しく並ぶ**レスポンシブなリスト UI を構築し、
`ScrollRect`, `VerticalLayoutGroup`, `ContentSizeFitter`, `LayoutElement` 各コンポーネントの
YAML 上の記録形式を確認する。絶対座標指定なしで子要素が自動整列する仕組みを理解する。

> **参照ドキュメント**: `08_ugui_canvas_format.md`, `09_ugui_elements_format.md`
> ⚠️ このシチュエーションは **未調査** のため MCP を使って自動構築・調査を行う

## 前提条件
- Canvas が存在するシーンが開かれていること

## 手順

### Step 1: ScrollView の基本セットアップ
- [ ] Canvas 配下に UI > Scroll View を作成する
- [ ] Scroll View の RectTransform: AnchorMin=(0,0), AnchorMax=(1,1), SizeDelta=(0,0) で Stretch に設定（全画面）
- [ ] シーンを保存し、ScrollRect コンポーネントの YAML を確認する:
  ```yaml
  --- !u!114 &{fileID}
  MonoBehaviour:
    m_EditorClassIdentifier: UnityEngine.UI::UnityEngine.UI.ScrollRect
    m_Content: {fileID: (ContentオブジェクトのRectTransform)}
    m_Vertical: 1
    m_Horizontal: 0
  ```

### Step 2: Content に VerticalLayoutGroup と ContentSizeFitter をアタッチ
- [ ] `Scroll View/Viewport/Content` を選択し、以下を Add Component する:
  - `Vertical Layout Group`（Spacing: 10, Padding: 10, ChildControlWidth: 1, ChildControlHeight: 1）
  - `Content Size Fitter`（Vertical Fit: Min Size または Preferred Size）
- [ ] YAML 確認: VerticalLayoutGroup のプロパティ一覧:
  ```yaml
  --- !u!114 &{fileID}
  MonoBehaviour:
    m_EditorClassIdentifier: UnityEngine.UI::UnityEngine.UI.VerticalLayoutGroup
    m_Spacing: 10
    m_ChildControlWidth: 1
    m_ChildControlHeight: 1
    m_ChildForceExpandWidth: 1
    m_ChildForceExpandHeight: 0
    m_Padding:
      m_Left: 10  m_Right: 10  m_Top: 10  m_Bottom: 10
  ```

### Step 3: ボタン+アイコン+テキストのセット要素を Content の子として追加
- [ ] Content の子として空の GameObject を作成し、以下を配置する:
  - Button コンポーネント付きの Panel（行の背景）
  - その子に Image（アイコン）と Text (TMP) を横並びに配置（HorizontalLayoutGroup で整列）
  - `Layout Element` で最低高さ (minHeight: 60) を指定する
- [ ] 同じ要素を3〜5個複製して Content 内に並べる
- [ ] YAML 確認: ContentSizeFitter のプロパティ:
  ```yaml
  MonoBehaviour:
    m_EditorClassIdentifier: UnityEngine.UI::UnityEngine.UI.ContentSizeFitter
    m_HorizontalFit: 0  # 0=Unconstrained, 1=MinSize, 2=PreferredSize
    m_VerticalFit: 2    # 2=PreferredSize
  ```

## 期待される差分 (または検証ポイント)
- [ ] ScrollRect の `m_Content` が Content GameObject の RectTransform を参照していること
- [ ] VerticalLayoutGroup の `m_ChildControlHeight: 1` が子要素の高さを親から制御する設定であること
- [ ] ContentSizeFitter の `m_VerticalFit: 2` (PreferredSize) が Content を子要素の合計高さに追従させる設定であること
- [ ] Content の RectTransform が `AnchorMin.y = 1`, `AnchorMax.y = 1`（上辺基準）で `m_Pivot.y = 1` に設定されていること
- [ ] 子要素に絶対座標を持たず `LayoutElement.minHeight` だけで高さが保証されていること
