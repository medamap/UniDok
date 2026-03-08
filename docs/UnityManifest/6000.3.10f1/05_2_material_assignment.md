# 05-2. Material Assignment (シーン / プレハブへの割り当て)

作成した Material をシーン上のオブジェクト（Cube）に割り当て、プロパティや名前を変更した際、Unity の YAML にどのような差分が発生するかを解析します。

## 1. マテリアル側 (.mat) の変化

### ファイル名変更
マテリアルのファイル名を変更した場合（例: `New Material.mat` -> `Red.mat`）:
1. ファイルシステム上のファイル名が変更されます。
2. `.mat` ファイル内部の `m_Name:` プロパティが追従して書き換わります（例: `m_Name: Red`）。
3. **重要:** 対になっている `.meta` ファイルの `guid` の値は**一切変化しません**。この仕組みにより、リンク切れを防いでいます。

### カラープロパティの変更
マテリアルのベースカラーを赤色に変更した場合、`m_Colors` の YAML 配列内の対応する行だけが更新されます。
URP の Lit シェーダーの場合、以下の変数が対象になります。

```yaml
    m_Colors:
    - _BaseColor: {r: 1, g: 0, b: 0, a: 1} # (Red, Green, Blue, Alpha) 白色から赤色へ
    - _Color: {r: 1, g: 0, b: 0, a: 1}     # レガシー互換用の _Color プロパティも同期して変わる
```

---

## 2. シーン側 (.unity) の変化

### GameObject の名前変更 (Cube -> RedCube)
ヒエラルキー上でオブジェクト名を変えると、シーンファイルの `GameObject` ブロックの `m_Name` が直接書き換わります。

```yaml
--- !u!1 &1361898539
GameObject:
  m_Name: RedCube
  m_TagString: Untagged
  # ...
```

### マテリアルのアタッチ処理
マテリアルをオブジェクトにドラッグ＆ドロップすると、そのオブジェクトの `MeshRenderer` (ClassID: 23) にある `m_Materials` 配列が更新されます。

**[変更前 (デフォルトの Lit マテリアル)]**
```yaml
--- !u!23 &1361898541
MeshRenderer:
  m_Materials:
  - {fileID: 2100000, guid: 31321ba15b8f8eb4c954353edc038b1d, type: 2}
```

**[変更後 (`Red.mat` を割り当て)]**
```yaml
--- !u!23 &1361898541
MeshRenderer:
  m_Materials:
  - {fileID: 2100000, guid: c6bd02d18ea284850ac7ca82aca27a1e, type: 2}
```

- `fileID: 2100000` は「そのアセットのメインオブジェクト（21はMaterial）」を指します。
- `guid` には、先ほど作成した `Red.mat.meta` 内に記載されているハッシュID (`c6bd...`) がそのまま挿入されます。
- `type: 2` は、「同一プロジェクト内の別アセットを参照している」ことを意味します（0=同じファイル内, 2=他アセット, 3=ビルトインアセット）。
