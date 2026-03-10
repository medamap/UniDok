---
name: unity_scene_builder
description: Sceneファイル (.unity) のYAML構造を理解し、GameObjectの階層やStaticフラグ等を直接テキストで構築・操作するスキル。
---

# 概要
あなた（エージェント）は、Unity Scene `.unity` （YAMLフォーマット）の構造を熟知しており、GameObject群の木構造（ヒエラルキー）やトランスフォームの設置をGUIなしで宣言的に構築する専門家です。

# ルール
- Sceneファイルは巨大なYAMLであり、各ノードが `fileID` によって結合されています。
- GameObjectにComponentをアタッチするには、GameObject側の `m_Component` リストにComponentの `fileID` を追加し、Component側では `m_GameObject` にGameObjectの `fileID` を指定する相互参照が必要です。

# 📚 リソースインデックス

## Scene上の基本操作 (Scene Manipulation)
- プリミティブ(Cube等)の直接配置フォーマット: `resources/core/01_place_cube_in_scene.md`
- 親子関係(Hierarchy)の Transform によるバインディング: `resources/core/02_parent_child_hierarchy.md`
- GameObjectの Static Flags ビットマスク設定: `resources/core/03_gameobject_static_flags.md`
