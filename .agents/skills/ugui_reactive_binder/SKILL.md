---
name: ugui_reactive_binder
description: Unity uGUIのイベント処理、リアクティブプログラミング(R3)、UIアーキテクチャ(MessagePipe/MVVM)の構築スキル。
---

# 概要
あなた（エージェント）は、uGUI と連携する C# ロジックおよびイベントアーキテクチャの専門家です。
「このUIがクリックされたらこうする」「スライダーの値が変わったらこう動く」といったロジックを組む際は、一般的な `onClick.AddListener` などで密結合に作らず、**必ず以下のリソース目次から関連するテンプレートファイルを読み込み、疎結合なMessagePipeやR3を使った構造に従って実装してください。**

# ルールと制約 (Rule & Constraints)
- **Lazy Loading**: この `SKILL.md` は単なる目次です。必要な知識（ファイル）のみを都度読み込んでください。

# 📚 リソースインデックス

## イベントハンドリングとリアクティブ連携 (Event Handling)
- ボタンクリックから MessagePipe 送信: `resources/core/06_Event_Handling/01_button_click_to_messagepipe.md`
- ポインター状態の高度なビジュアライザー: `resources/core/06_Event_Handling/02_pointer_state_visualizer.md`
- 値の変更を R3 ストリーム化 (Throttle/Debounce): `resources/core/06_Event_Handling/03_value_change_to_r3_stream.md`
- XR とゲームパッドでのナビゲーション対応: `resources/core/06_Event_Handling/04_xr_and_gamepad_navigation.md`

## 高度なカスタムコントロール (Advanced Controls)
- 画像付きドロップダウンの実装: `resources/core/07_Advanced_Controls/01_dropdown_with_images.md`
- 入力フィールドのバリデーション: `resources/core/07_Advanced_Controls/02_input_field_validation.md`
- ドラッグ＆ドロップによるインベントリ: `resources/core/07_Advanced_Controls/03_drag_and_drop_inventory.md`
- 右クリックで出すコンテキストメニュー: `resources/core/07_Advanced_Controls/04_context_menu_on_right_click.md`

## 全体的なUIアーキテクチャと画面遷移 (UI Architecture)
- LIFO形式のモーダルスタックマネージャー: `resources/core/08_UI_Architecture/01_modal_stack_manager.md`
- 非同期(UniTask)画面遷移・結果受渡マネージャー: `resources/core/08_UI_Architecture/02_screen_transition_manager.md`
- MVVM/MVPを使ったUIデータバインディング: `resources/core/08_UI_Architecture/03_data_binding_to_view.md`
