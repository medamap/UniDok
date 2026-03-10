# Canvas と EventSystem を作成する（uGUI ルートの生成）

## 目的
シーンに Canvas (UI) を追加した際に自動生成される Canvas と EventSystem の2つの GameObject、
それぞれのコンポーネント構成（RectTransform, Canvas, CanvasScaler, GraphicRaycaster, EventSystem, StandaloneInputModule）
と YAML フォーマットを確認する。

> **参照ドキュメント**: `08_ugui_canvas_format.md`

## 前提条件
- シーンが開かれていること（Canvas が存在しないこと）

## 手順
- [ ] メニュー GameObject > UI > Canvas を実行する
- [ ] Canvas と EventSystem の2つの GameObject が自動生成されることを確認する
- [ ] シーンを保存し、`.unity` ファイル内の以下を確認する:

  **EventSystem GameObject** (`m_Layer: 0`):
  - Transform (ClassID: 4)
  - EventSystem MonoBehaviour: `m_EditorClassIdentifier: UnityEngine.UI::UnityEngine.EventSystems.EventSystem`
  - StandaloneInputModule MonoBehaviour

  **Canvas GameObject** (`m_Layer: 5` ← UI レイヤー):
  - RectTransform (ClassID: 224、通常の Transform ではない)
  - Canvas (ClassID: 223): `m_RenderMode: 0` (= ScreenSpaceOverlay)
  - CanvasScaler MonoBehaviour: `UnityEngine.UI::UnityEngine.UI.CanvasScaler`
  - GraphicRaycaster MonoBehaviour

## 期待される差分 (または検証ポイント)
- [ ] Canvas の `m_Layer: 5`（UI レイヤー）が設定されることを確認
- [ ] Transform ではなく `RectTransform (ClassID: 224)` が使われていること
- [ ] Canvas ルートの `RectTransform` は `m_AnchorMin/Max: {x:0, y:0}` で、`m_SizeDelta: {x:0, y:0}` であること
- [ ] EventSystem が必ず一緒に生成されること（ボタン等のクリック判定に必須）
- [ ] `m_RenderMode: 0` = ScreenSpaceOverlay（デフォルト）であること
