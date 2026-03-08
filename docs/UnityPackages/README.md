# Unity Packages Knowledge Base

このディレクトリ (`UnityPackages/`) は、Unity の各プロジェクトで使用される共通の **パッケージ群（内蔵モジュールおよび外部提供パッケージ）** の情報を、Unity 本体のバージョンとは「独立した軸」として蓄積・管理するための場所です。

UnityManifest が「プロジェクト全体の設定」を記録するのに対し、このディレクトリは「1つ1つのコンポーネント（パッケージ）の役割やバージョン情報」を辞書的にまとめる役割を持ちます。

## ディレクトリ構造の構想

```text
UnityPackages/
├── README.md               # このファイル
├── BuiltInModules/         # Unity本体に同梱されている標準モジュール群 (com.unity.modules.*)
│   ├── physics.md          # com.unity.modules.physics (物理エンジン)
│   ├── physics2d.md        # com.unity.modules.physics2d (2D物理エンジン)
│   ├── ui.md               # com.unity.modules.ui (UIシステム)
│   └── ...
└── CorePackages/           # 個別にバージョンが進行する主要パッケージ群
    ├── render-pipelines.universal.md # com.unity.render-pipelines.universal (URP)
    ├── inputsystem.md      # com.unity.inputsystem (新しいInput System)
    ├── test-framework.md   # com.unity.test-framework (テスト用フレームワーク)
    └── ...
```

## 各パッケージファイルの記述ルール案

ファイル内には、以下の情報を中心にまとめます。

1. **Package ID**: 例) `com.unity.inputsystem`
2. **概要・機能**: そのパッケージが何を提供するのか（自動生成時に必要となる機能・インポート理由）
3. **バージョン履歴と動作確認済みUnityバージョン**:
   - 例) `1.18.0` - Unity 6000.3.10f1 でのデフォルト（Universal 3D テンプレート）
4. **公式リファレンス / HTTP 情報**: 
   - パッケージの公式ドキュメントURLや、アクセス可能なリポジトリ情報（公式のPackage Registryなど）があれば記載し、後からAIがスクレイピングして詳細分析できるようにする。
5. **依存関係 (Dependencies)**: このパッケージを入れると連鎖的に何が入るか、あるいは何に依存しているか。
