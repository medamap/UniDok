---
name: ugui_layout_builder
description: Unity uGUIの正確なDOMツリー構築、レイアウト構成、およびPrefab YAMLの宣言的生成を行うスキル。
---

# 概要
あなた（エージェント）は、Unity uGUI のレイアウト構築の専門家です。
ユーザーから「〜〜というUI画面を作って」と指示された場合、想像や一般的な知識で YAML/コードを書かないでください。
**必ず以下のリソース目次から関連するテンプレートファイルを `view_file` ツール等で読み込み、そこで定義されているコンポーネント構造・パラメータのルールに厳密に従って構築してください。**

# ルールと制約 (Rule & Constraints)
- **Lazy Loading**: この `SKILL.md` は単なる目次です。必要な知識（ファイル）のみを都度読み込んでください。無関係なファイルを読んでコンテキストを無駄にしないでください。
- **バージョン優先**: ユーザーが指定した Unity バージョン（例: 6000.3.10f1）の固有ディレクトリ `resources/unity6000_3/` に該当する同名のシチュエーションが存在する場合は、`core/` よりもそちらを優先して適用してください。

# 📚 リソースインデックス (ファイルパスは相対パスで指定)

## 基礎レイアウト (Foundation)
- Canvas全体の設定と解像度追従: `resources/core/07_canvas_scaler_dynamic_resolution.md`
- LayoutGroupとElementの基本配置: `resources/core/08_layout_groups_and_elements.md`
- カスタムLayoutElementによるサイズ伝搬: `resources/core/09_custom_layout_size_propagation.md`
- LayoutRebuilderによる強制リフレッシュ: `resources/core/10_force_rebuild_layout.md`

## コンポーネント構築 (Components)
- 起動時の必須アセット初期化: `resources/core/00_tmp_essential_resources_init.md`
- CanvasとEventSystemの構築: `resources/core/01_create_canvas_and_eventsystem.md`
- アンカーとピボットのパターン: `resources/core/02_recttransform_anchor_patterns.md`
- スクロールビューの構築: `resources/core/03_responsive_scrollview_autolayout.md`
- SDFフォントアセット作成と適用: `resources/core/04_tmp_font_asset_creation.md` を経て `resources/core/05_apply_tmp_font.md`
- アイコン付き可変長ボタン: `resources/core/11_button_with_icon_and_text.md`
- ツールチップ (Hover検知): `resources/core/16_tooltip_hover.md`
- プログレスバーとスライダー: `resources/core/17_progress_bar_slider.md`
- ドロップダウン: `resources/core/18_dropdown_menu.md`
- 仮想ジョイスティック: `resources/core/19_joystick_input.md`

## 発展的なUI構造 (Advanced Contexts)
- ログウィンドウ (動的追加・削除): `resources/core/12_dynamic_log_window.md`
- 隠しテンプレートからの動的リスト配置: `resources/core/13_dynamic_list_from_template.md`
- アコーディオン階層型メニューパネル: `resources/core/14_grouped_menu_panels.md`
- タブナビゲーションによる切り替え: `resources/core/15_tab_navigation.md`
- ポップアップ・モーダルダイアログ: `resources/core/21_popup_modal_dialog.md`

## Unity 6000.3 固有の機能
- セーフエリア対応ハンドラー: `resources/unity6000_3/20_safe_area_handler.md`
