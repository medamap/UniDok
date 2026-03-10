# Button Click を MessagePipe に Publish する設計 (疎結合UIアーキテクチャ)

## 目的
uGUI の `Button.onClick` などを直接ゲームロジック（例: PlayerController）や別階層のマネージャーに紐付けると、シーン上の物理的な依存関係（ヒエラルキーの結合）が発生し、UIの変更や自動生成が非常に困難になる。
これを防ぐため、クリック時に特定の `MessagePipe` メッセージを Publish するだけの「疎結合な中継コンポーネント」を配置するパターンをドキュメント化する。

## シナリオ
- 『攻撃ボタン』が押されたら、UI側は「誰のメソッドを呼ぶか」を知る必要はない。
- 単純に `AttackCommand` という struct（メッセージ）を MessagePipe のバスに投げる（Publish）だけ。
- プレイヤー側はそれを受信（Subscribe）して動く。

## 前提
- プロジェクトに `MessagePipe` および `MessagePipe.VContainer` (依存性注入用) などのセットアップが完了していること。

## コンポーネントツリー (概念)

```
[UI Canvas]
 └── [Attack Button] (Button, UIMessagePublisher)
 
[Game World]
 └── [Player Character] (PlayerAttackSubscriber)
```

## 実装例 (C#)

### 1. メッセージ型の定義

```csharp
// アプリケーション全体で共有されるメッセージ構造体
public readonly struct GameCommandMessage
{
    public readonly string CommandId;
    public readonly string Payload; // json等、必要に応じて

    public GameCommandMessage(string commandId, string payload = "")
    {
        CommandId = commandId;
        Payload = payload;
    }
}
```

### 2. UI側にアタッチする中継 Publisher

uGUI イベント（インスペクタ上の Event）からこの `OnClickPublish` を C# メソッドとして呼ぶことで、文字列ベースまたは Enum ベースでメッセージを投げる。

```csharp
using UnityEngine;
using MessagePipe;
using VContainer;

public class UICommandPublisher : MonoBehaviour
{
    private IPublisher<GameCommandMessage> publisher;

    // VContainer 等で依存注入される
    [Inject]
    public void Construct(IPublisher<GameCommandMessage> publisher)
    {
        this.publisher = publisher;
    }

    // uGUIの Button.onClick からこのメソッドを呼ぶ
    // インスペクタ（引数）から "Attack" などを渡す
    public void OnClickPublish(string commandId)
    {
        publisher?.Publish(new GameCommandMessage(commandId));
    }
}
```

## YAML ジェネレーション (UniDok) における利点
このパターンを採用すると、YAML上で構築すべき `m_OnClick` のコールバックは以下のように固定化される。

```yaml
  m_OnClick:
    m_PersistentCalls:
      m_Calls:
      - m_Target: {fileID: (同オブジェクトに付与した UICommandPublisher のID)}
        m_TargetAssemblyTypeName: UICommandPublisher, Assembly-CSharp
        m_MethodName: OnClickPublish
        m_Mode: 5        # String パラメータ付きコールバック
        m_Arguments:
          m_ObjectArgument: {fileID: 0}
          m_ObjectArgumentAssemblyTypeName: UnityEngine.Object, UnityEngine
          m_IntArgument: 0
          m_FloatArgument: 0
          m_StringArgument: "AttackCommand"
          m_BoolArgument: 0
        m_CallState: 2
```

**解説:**
- `m_Target` は他の GameObject への依存を持つ必要がなくなり、「自分自身に付いているスクリプト `UICommandPublisher`」を指すだけで完結する（Local ID だけで自己完結可能）。
- `m_StringArgument` さえCLIから書き換えれば、あらゆる動作を行うボタンの使い回し（ジェネレータ化）が可能になる。
- つまり、UI アセットとゲームロジックの **完全な分離** が実現する。
