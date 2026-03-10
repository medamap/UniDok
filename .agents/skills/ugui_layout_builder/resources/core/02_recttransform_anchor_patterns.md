# Panel の RectTransform アンカーパターンを設定する

## 目的
Canvas の子 UI 要素（Panel / Image）の `RectTransform` にある `m_AnchorMin`, `m_AnchorMax`,
`m_AnchoredPosition`, `m_SizeDelta`, `m_Pivot` の各値が、UI の配置パターン（全画面・上固定・中央固定）ごとに
どのように変わるかを1つずつ確認する。

> **参照ドキュメント**: `09_ugui_elements_format.md`

## 前提条件
- Canvas が存在するシーンが開かれていること

## 手順 (3パターンをそれぞれ作成して確認する)

### パターン A: 全画面 Stretch（画面全体に引き伸ばす）
- [ ] Canvas 配下に Panel (UI > Panel) を作成する
- [ ] RectTransform を以下の値に設定する: AnchorMin=(0,0)、AnchorMax=(1,1)、Position=(0,0)、SizeDelta=(0,0)
- [ ] YAML 確認: `m_AnchorMin: {x: 0, y: 0}`, `m_AnchorMax: {x: 1, y: 1}`, `m_SizeDelta: {x: 0, y: 0}`

### パターン B: 上固定ヘッダー（上辺基準・高さ固定）
- [ ] AnchorMin=(0,1)、AnchorMax=(1,1)、AnchoredPosition=(0,-182.5)、SizeDelta=(0,365)、Pivot=(0.5,0) に設定
- [ ] YAML 確認: `m_AnchoredPosition: {x: 0, y: -182.5}`, `m_SizeDelta: {x: 0, y: 365}`, `m_Pivot: {x: 0.5, y: 0}`

### パターン C: 中央固定サイズ（中央揃え・幅と高さを指定）
- [ ] AnchorMin=(0.5,0.5)、AnchorMax=(0.5,0.5)、SizeDelta=(300,200)、Pivot=(0.5,0.5) に設定
- [ ] YAML 確認: `m_AnchorMin: {x: 0.5, y: 0.5}`, `m_SizeDelta: {x: 300, y: 200}`

### 親の変化確認
- [ ] 各パネルを親 Panel の子として配置し、親の `m_Children` に子の fileID が追記されることを確認する

## 期待される差分 (または検証ポイント)
- [ ] `m_Father: {fileID: (親 RectTransform の ID)}` が正しく設定されること
- [ ] 絶対座標は AnchorMin==AnchorMax の場合のみ使う（= Center パターン）
- [ ] Stretch パターンでは `m_SizeDelta: {x:0, y:0}` が「親にぴったり合わせる」ことを意味すること
