# GameObject を Static フラグ付きで配置する

## 目的
Hierarchy 上でオブジェクトの Static チェックボックスをオンにした場合（または個別フラグを設定した場合）、
`.unity` ファイル内の `m_StaticEditorFlags` にどのビットフラグが記録されるかを確認する。

> **参照ドキュメント**: `02_scene_format.md`

## 前提条件
- Cube などの GameObject がシーンに配置済みであること

## 手順
- [ ] Hierarchy で GameObject を選択し、Inspector 右上の「Static」チェックボックスをオンにする
- [ ] 「Set children as static?」のダイアログが出た場合は「Yes, change children」を選択する
- [ ] シーンを保存する
- [ ] `.unity` の対象 `GameObject` ブロックを開き `m_StaticEditorFlags` の値を記録する

## 期待される差分 (または検証ポイント)
- [ ] Static 全フラグ ON の場合: `m_StaticEditorFlags: 4294967295`（または同等の値）が設定される
- [ ] 特定のフラグ（例: Lightmap Static のみ）の場合はビットフラグの組み合わせ値が設定される
- [ ] 初期値 `m_StaticEditorFlags: 0`（= 全て未設定）と比較して差分を確認すること
