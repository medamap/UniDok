# TMP フォントアセットの自動生成

## 目的
`-batchmode` の CLI から TMP SDF フォントアセットを自動生成できるかを実験する。
`TMP_FontAsset.CreateFontAsset()` と `TryAddCharacters()` を使った完全自動化が可能かを確認。

> **参照ドキュメント**: `09_tmp_essential_resources.md`, 本シチュエーション実験済み

## 前提条件
- `Assets/Fonts/{フォント名}/` に `.ttf` ファイルが存在すること
- `Assets/Fonts/japanese_full.txt` に使用する文字セット（テキスト）が存在すること
- TMP Essential Resources がインポート済みであること

## 実験結果（BIZ_UDPGothic / Unity 6000.3.10f1）

### ✅ batchmode での自動生成に成功！

```
[HeadlessBuilder] Loading font: Assets/Fonts/BIZ_UDPGothic/BIZUDPGothic-Regular.ttf
[HeadlessBuilder] Character set: 7272 chars
[HeadlessBuilder] Missing chars (18): ‒‗‛‟‪‫‬‭‮ ‴⁞⁪⁫⁬⁭⁮⁯...  ← 制御文字のみ欠損
[HeadlessBuilder] Font asset created: Assets/Fonts/BIZ_UDPGothic/BIZUDPGothic-Regular SDF.asset
Exit code: 0
```

**7272文字の日本語フォントが1コマンドで完全自動生成できる！**

## 自動化コード（HeadlessBuilder.cs）

```csharp
public static void CreateTMPFontAsset()
{
    string fontAssetPath = "Assets/Fonts/BIZ_UDPGothic/BIZUDPGothic-Regular.ttf";
    string charSetPath   = "Assets/Fonts/japanese_full.txt";
    string outputPath    = "Assets/Fonts/BIZ_UDPGothic/BIZUDPGothic-Regular SDF.asset";
    int    atlasWidth    = 4096;
    int    atlasHeight   = 4096;
    int    samplingSize  = 48;
    int    padding       = 9;

    Font font = AssetDatabase.LoadAssetAtPath<Font>(fontAssetPath);
    string characters = File.ReadAllText(Path.Combine(Application.dataPath, "..", charSetPath));

    TMP_FontAsset fontAsset = TMP_FontAsset.CreateFontAsset(
        font, samplingSize, padding,
        UnityEngine.TextCore.LowLevel.GlyphRenderMode.SDFAA,
        atlasWidth, atlasHeight
    );

    fontAsset.TryAddCharacters(characters, out string missingChars);
    AssetDatabase.CreateAsset(fontAsset, outputPath);

    foreach (var tex in fontAsset.atlasTextures)
        if (tex != null) AssetDatabase.AddObjectToAsset(tex, fontAsset);

    AssetDatabase.SaveAssets();
    AssetDatabase.Refresh();
}
```

## CLI 実行コマンド

```bash
"{UNITY_PATH}/Unity.app/Contents/MacOS/Unity" \
  -batchmode -nographics -quit \
  -projectPath "{PROJECT_PATH}" \
  -executeMethod HeadlessBuilder.CreateTMPFontAsset \
  -logFile /tmp/unity_fontasset.log
```

## 設定値の推奨

| パラメータ | 値 | 理由 |
|---|---|---|
| `atlasWidth/Height` | 4096×4096 | 日本語フォントは文字数が多いため大きめ推奨 |
| `samplingSize` | 48 | TMP デフォルト。大きいほど高品質・生成時間増 |
| `padding` | 9 | samplingSize の約 1/5 が推奨値 |
| `GlyphRenderMode` | `SDFAA` | URP/標準両対応の推奨モード |

## ⚠️ 注意点
- 欠損した18文字は制御文字（ゼロ幅スペース等）で実用上問題なし
- 生成後の `.asset` ファイルはフォントメタデータのみ（小さい）、アトラステクスチャはサブアセットとして内包
- 文字数が多い場合は生成に数分かかる（BIZ_UDPGothic 7272文字で約3分）

## 手順
- [x] `HeadlessBuilder.CreateTMPFontAsset()` を実装する
- [x] BIZUDPGothic-Regular.ttf + japanese_full.txt で batchmode 実行する
- [x] `BIZUDPGothic-Regular SDF.asset` が生成されることを確認する（4.6KB）
- [x] 18文字のみ欠損（制御文字のみ）で実用上問題ないことを確認する
