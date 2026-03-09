# 04. MonoBehaviour Format (.cs -> .unity/.prefab)

作成した C# スクリプト (`MonoBehaviour` 継承クラス) を Unity のシーン上に配置したオブジェクトにアタッチした場合、YAML 上でどのようにシリアライズ（保存）されるかを解析しました。

## 1. アタッチされたオブジェクト側の変化
スクリプトがアタッチされた `GameObject` には、コンポーネント配列（`m_Component`）の中に新しいコンポーネントへの参照が追加されます。

```yaml
--- !u!1 &1429734428
GameObject:
  m_Name: UniDokSampleBehaviour # (今回はこの名前のオブジェクトにアタッチされた想定)
  m_Component:
  - component: {fileID: 1429734430} # Transform
  - component: {fileID: 1429734429} # 新しく追加された MonoBehaviour
```

## 2. MonoBehaviour ブロックのシリアライズ構造
スクリプト実体への参照と、フィールド（プロパティ）の設定値を保持するブロック（ClassID: 114）が YAML 上に生み出されます。

```yaml
--- !u!114 &1429734429
MonoBehaviour:
  m_GameObject: {fileID: 1429734428} # アタッチ先の GameObject を逆参照
  m_Enabled: 1
  m_Script: {fileID: 11500000, guid: 63ebc911e7d4446258b56b6202a12aa7, type: 3}
  m_Name: 
  m_EditorClassIdentifier: Assembly-CSharp::UniDokSampleBehaviour
  intField: 0
```

### 重要なプロパティの解説
1. **`m_Script`**:
   - 実行すべきスクリプトの実体を指し示します。
   - `fileID: 11500000` は「外部スクリプトアセット」を意味するマジックナンバーです。
   - `guid: 63ebc9...` は、`Assets/UniDok/UniDokSampleBehaviour.cs.meta` 内に記載されているハッシュIDそのものです。ここで C# スクリプトとのリンクが確立されます。
2. **`m_EditorClassIdentifier`**:
   - `<アセンブリ名>::<クラス名>` の形式になります。デフォルトでは `Assembly-CSharp::UniDokSampleBehaviour` のように記録されます。
3. **カスタムフィールド（`[SerializeField]`）の保存**:
   - スクリプト側に `[SerializeField] private int intField;` と定義した変数は、この YAML ブロックの一番下に **`intField: 0`** のように直接シリアライズされて書き出されます。
   - `string` や他の `GameObject` への参照なども、同階層にプロパティと値のペア、または YAML オブジェクト/配列形式で記録されます。

## 自動生成自動化における要点
この仕組みにより、AIやスクリプトから「任意の C# クラスをアタッチして、その初期パラメータを設定した状態」を完全自動生成することが可能です。

**生成の手順:**
1. C# スクリプトファイル (`.cs`) と、ランダムに割り当てた GUID 入りメタファイル (`.meta`) をセットで書き出す。
2. アタッチ先のオブジェクトデータ（シーンまたは Prefab）の YAML 生成時に、`MonoBehaviour (114)` ブロックを追加する。
3. `m_Script.guid` に 1.のメタファイルの GUID を指定する。
4. `MonoBehaviour` ブロックの末尾に、AIが決定した初期値（例: `intField: 42`, `speed: 10.5`）を文字列として書き込む。
5. 最後に `GameObject (1)` の `m_Component` 配列に、生成した `MonoBehaviour` の `fileID` 参照を追加する。
