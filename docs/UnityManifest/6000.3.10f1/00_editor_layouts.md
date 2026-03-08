# 00-2. Editor Layouts (UserSettings)

Unity Editorのウィンドウ配置（レイアウト設定）は `UserSettings/Layouts/` フォルダ配下に保存されます。
これらは `.dwlt` (Default Window Layout Text) という拡張子を持つ YAML 形式のファイルです。

## Layoutファイルの更新タイミングについて
**重要**: Editorのレイアウト変更や、Hierarchy の開閉状態などは、操作直後ではなく **Unity Editor を終了（またはレイアウトを手動でSave）したタイミング** で初めてファイルに書き込まれます。

## `default-6000.dwlt` の構造解析

デフォルトレイアウト（Default）から、2 by 3 などの別レイアウトに変更しエディタを終了した際の差分を解析した結果、以下の構造で構成されていることが判明しました。

### 1. ウィンドウコンテナ構造
エディタの画面分割状態は `m_RootView` (ClassID: 120) として木構造で記録されます。
各ペインのサイズや位置がここに記述されます。

```yaml
--- !u!114 &2
MonoBehaviour:
  m_Script: {fileID: 12004, guid: ..., type: 0} # MainWindow
  m_RootView: {fileID: 3}
  # ... ウィンドウサイズ等の情報
--- !u!114 &3
MonoBehaviour:
  m_Script: {fileID: 12008, guid: ..., type: 0} # SplitView (分割)
  m_Children:
  - {fileID: 4}
  - {fileID: 5}
```

### 2. 各ウィンドウの状態 (Scene, Game, Hierarchy など)
各パネルの具象的な状態は、独立した MonoBehaviour ブロックとして記録されます。

#### Hierarchyウィンドウの例
開閉状態 (`m_ExpandedIDs`) や選択状態 (`m_SelectedIDs`) が保存されます。
```yaml
--- !u!114 &15
MonoBehaviour:
  m_Script: {fileID: 12061, guid: 0000000000000000e000000000000000, type: 0}
  m_TitleContent:
    m_Text: Hierarchy
  m_SceneHierarchy:
    m_TreeViewState:
      scrollPos: {x: 0, y: 0}
      m_SelectedIDs: [特定のインスタンスID]
      m_ExpandedIDs: [開かれているノードのID]
```

#### Sceneウィンドウの例
カメラ位置、Gizmoの表示設定などが保存されます。
```yaml
  m_TitleContent:
    m_Text: Scene
  m_WindowGUID: 4fccd038db93b40bfb3320c55d6969ac
  m_CameraSettings:
    m_Speed: 1
  m_LastSceneViewRotation: {x: 0, y: 0, z: 0, w: 0}
```

### 自動化・プロジェクト生成時の扱い
- `UserSettings/` フォルダは**通常 Git 管理から除外（.gitignore）**されるべきものです。
- チーム開発において、個人のウィンドウ配置情報を共有してしまうのを防ぐためです。
- 自動生成ツールを作る場合も、基本的にはこのフォルダは生成対象外（あるいはデフォルト設定ファイルのコピーにとどめる）とするのが一般的です。
