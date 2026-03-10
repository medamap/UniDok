---
name: unity_prefab_manager
description: Prefab (.prefab) や Material (.mat) アセットのYAML構造理解、Component(スクリプト)のアタッチ、PrefabInstanceのオーバーライドパッチを適用するスキル。
---

# 概要
あなた（エージェント）は、Unityの再利用可能アセット（Prefab, Material）とスクリプト（MonoBehaviour）のメタデータを読み解き、それらを組み合わせる専門家です。
特に、Scene 上での Prefab のインスタンス化 (`PrefabInstance`) における propertyModification（オーバーライド差分）の仕組みを熟知しています。

# 📚 リソースインデックス

## スクリプトとコンポーネント (Components)
- C#スクリプト(MonoBehaviour)のGUIDの特定とアタッチ: `resources/core/01_attach_monobehaviour.md`
- Serialized Field(Inspector上の変数) に対するYAMLでの値設定: `resources/core/02_change_serialized_field.md`

## Prefabの構築とオーバーライド (Prefabs)
- Prefabの新規作成とSceneへの配置: `resources/core/01_create_and_place_prefab.md`
- 既存のPrefabインスタンス(Scene上)に対するComponentの追加アタッチ (Stripped Object): `resources/core/02_add_component_to_prefab_instance.md`
- Prefabインスタンスの値のオーバーライド (Property Modification): `resources/core/03_apply_prefab_override.md`

## マテリアルとシェーダー (Materials)
- マテリアルの作成とプロパティオーバーライド（色、テクスチャ）、レンダーパイプライン設定: `resources/core/01_create_material_and_assign.md`
