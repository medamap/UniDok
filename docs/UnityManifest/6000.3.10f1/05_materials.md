# 05. Material Format (.mat)

Unityにおけるマテリアル（材質・シェーダー設定）の実体は `.mat` ファイルに YAML 形式で保存されます。
また、他のアセットと同様に、GUID を保持する `.meta` ファイルが対になって生成されます。

## 1. .meta ファイルの構造
マテリアルが作成されると、Unity は必ず一意の識別子 (GUID) をメタファイルに記録します。
この GUID を使って、シーン内の MeshRenderer などからマテリアルが参照されます（ファイル名ではありません）。

**例: `Assets/New Material.mat.meta`**
```yaml
fileFormatVersion: 2
guid: c6bd02d18ea284850ac7ca82aca27a1e
NativeFormatImporter:
  mainObjectFileID: 2100000
```
- `guid`: このマテリアル固有のハッシュID。
- `mainObjectFileID: 2100000`: マテリアルファイルのルートとなる ClassID ベースの値（21は Materialクラスを示す）。

---

## 2. .mat ファイルの構造
マテリアル本体の設定ファイルです。割り当てられているシェーダーの参照と、そのシェーダーが持つプロパティ（色やテクスチャなど）の現在値が記録されます。

**例: `Assets/New Material.mat` (Universal 3D テンプレートのデフォルト状態)**

### ヘッダーとシェーダー参照
```yaml
%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!21 &2100000
Material:
  m_Name: New Material
  m_Shader: {fileID: 4800000, guid: 933532a4fcc9baf4fa0491de14d08ed7, type: 3}
```
- `!u!21`: Material の ClassID。
- `m_Shader`: 使用しているシェーダーへの参照。ここでは Universal Render Pipeline のデフォルト Lit シェーダー（GUID: `933...`）が使われています。

### プロパティの保存 (m_SavedProperties)
シェーダーに露出している各種パラメータ（テクスチャ、数値、色）の現在値が保存されています。

#### 1. テクスチャ参照 (m_TexEnvs)
```yaml
  m_SavedProperties:
    m_TexEnvs:
    - _BaseMap:
        m_Texture: {fileID: 0} # テクスチャが割り当てられていない状態
        m_Scale: {x: 1, y: 1}
        m_Offset: {x: 0, y: 0}
```

#### 2. 数値パラメータ (m_Floats)
```yaml
    m_Floats:
    - _Cutoff: 0.5
    - _Metallic: 0
    - _Smoothness: 0.5
    - _Surface: 0
    - _ZWrite: 1
```

#### 3. カラーパラメータ (m_Colors)
```yaml
    m_Colors:
    - _BaseColor: {r: 1, g: 1, b: 1, a: 1} # RGBAの白
    - _EmissionColor: {r: 0, g: 0, b: 0, a: 1}
```

## 自動化における要点
自動生成ツールでマテリアルを生成・割り当てする場合、以下の手順を踏む必要があります：
1. `uuidgen` （または同等のランダム生成アルゴリズム）で一意の GUID を生成する。
2. 上記フォーマットに則った `.mat` ファイルをテキストとして書き出す。
3. 生成した GUID を記述した `.meta` ファイルをペアの同じ階層に書き出す。
4. シーンやプレハブの `MeshRenderer` の YAML において、`m_Materials` の `guid` 部分に先ほど生成した GUID を埋め込む。
