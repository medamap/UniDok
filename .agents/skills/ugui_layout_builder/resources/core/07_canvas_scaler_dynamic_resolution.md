# Canvas Scaler を用いた動的解像度・アスペクト比対応の基本

## 目的
どのような解像度やアスペクト比でも UI のレイアウトをなるべく崩さずに保持するため、Canvas のルートにアタッチされる `CanvasScaler` コンポーネントの設定ファイル（YAML）上の表現と、設定パターンの定石をドキュメント化する。

## 前提条件
- シーンに `Canvas` と `EventSystem` が存在すること。
- Canvas オブジェクトには必ず `Canvas`, `CanvasScaler`, `GraphicRaycaster` がアタッチされていること。

## 手順・設定パターン

### パターン A: Scale With Screen Size (画面サイズに合わせたスケーリング)
もっとも一般的なスマートフォン向けの設定。基準解像度（1920x1080など）を作り、縦横比に合わせて画面を引き伸ばす。

- [ ] Canvas を選択し、Canvas Scaler の `UI Scale Mode` を `Scale With Screen Size` に変更する。
- [ ] `Reference Resolution` を目的のベース解像度に設定する（例: X=1920, Y=1080）。
- [ ] `Screen Match Mode` を `Match Width Or Height` にし、`Match` スライダーの値を決める。
  - 横長（ランドスケープ）メインなら Height(1) に合わせる。
  - 縦長（ポートレート）メインなら Width(0) に合わせるか、中間(0.5) を取る。

**YAML 出力例:**
```yaml
--- !u!114 &{fileID}
MonoBehaviour:
  m_EditorClassIdentifier: UnityEngine.UI::UnityEngine.UI.CanvasScaler
  m_UiScaleMode: 1        # 0: Constant Pixel, 1: Scale With Screen Size, 2: Constant Physical Size
  m_ReferencePixelsPerUnit: 100
  m_ScaleFactor: 1
  m_ReferenceResolution: {x: 1920, y: 1080}
  m_ScreenMatchMode: 0    # 0: Match Width Or Height, 1: Expand, 2: Shrink
  m_MatchWidthOrHeight: 0 # 0=Width, 1=Height (スライダー値)
```

### パターン B: オートレイアウトに任せる (Constant Pixel Size)
PCゲームや、解像度に依存せず完全にアンカーと LayoutGroup だけで UI を構築する高度な設定。
スケーリングは行わず、UIの物理サイズはピクセルに固定される。

- [ ] Canvas Scaler の `UI Scale Mode` を `Constant Pixel Size` に変更。
- [ ] Scale Factor で全体を何倍するか手動制御可能（通常は 1）。

**YAML 出力例:**
```yaml
--- !u!114 &{fileID}
MonoBehaviour:
  m_EditorClassIdentifier: UnityEngine.UI::UnityEngine.UI.CanvasScaler
  m_UiScaleMode: 0
  m_ReferencePixelsPerUnit: 100
  m_ScaleFactor: 1
```

## 期待される差分・検証ポイント
- [ ] CLI からシーンを生成する際、Canvas オブジェクトを作成したら必ず `CanvasScaler` (m_UiScaleMode=1) を付与し、Reference Resolution を適切に指定する。
- [ ] この `CanvasScaler` を基盤として、子要素の `RectTransform` (Anchor 設定) を組み合わせることで、完全なレスポンシブ UI が実現されることを確認する。
