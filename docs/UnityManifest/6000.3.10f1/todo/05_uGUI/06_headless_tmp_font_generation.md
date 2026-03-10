# TMP SDF Font Asset Auto-Generation Pipeline (External GPU-less)

This situation template details the completely headless, bare-metal friendly pipeline for generating TextMesh Pro (TMP) SDF font assets. It overcomes Unity's batch mode limitations (which cannot access the GPU to generate SDFs) by relying on external CPU-based tools and Python.

## Scenario

We want to fully automate the creation of a TMP SDF Font Asset (e.g., `BIZ UDPGothic`) for use in uGUI.
Because `TMP_FontAsset.CreateFontAsset()` fails in Unity batch mode (`-nographics`) due to reliance on the GPU for the distance field calculations, we use `msdf-atlas-gen` to generate the atlas PNG and layout JSON externally, and then a Python script to synthesize a Unity `.asset` (YAML) file.

## Prerequisites & Tools

1.  **msdf-atlas-gen**: A CLI tool that generates MSDF/SDF atlases from a TTF/OTF.
    *   *Repository*: https://github.com/Chlumsky/msdf-atlas-gen
    *   Must be built from source (CMake).
2.  **fonttools (Python)**: Required to extract character-to-glyph-index mapping (cmap) from the TTF.
    *   `pip3 install fonttools`
3.  **msdf_to_tmp_asset.py**: A custom Python bridge script that reads the TTF, JSON, and PNG, and generates the Unity `.asset` YAML format.

## Japanese Character Set (Fallback & Credit)

SDF generation requires a predefined list of characters to bake into the atlas. We use a standard comprehensive list of Japanese characters.

**Source Credit**: The character list used as the standard fallback is provided by GitHub user **kgsi** via a Gist. We are extremely grateful for this public resource which makes Japanese font generation much easier.
*   URL: https://gist.github.com/kgsi/ed2f1c5696a2211c1fd1e1e198c96ee4#file-japanese_full-txt

### Downloading the Character Set

```bash
curl -sL https://gist.githubusercontent.com/kgsi/ed2f1c5696a2211c1fd1e1e198c96ee4/raw/ -o "japanese_full.txt"
```

## Pipeline Execution

### 1. Generate SDF Atlas & JSON (msdf-atlas-gen)
Run the external tool to generate the atlas. To avoid issues with specific character encodings on the command line, it's often safer to use the `-allglyphs` flag if a character set text file causes parsing errors, but ideally, you'd feed it the `japanese_full.txt`.

```bash
msdf-atlas-gen -font "BIZUDPGothic-Regular.ttf" -type sdf -format png -imageout "BIZUDPGothic-Regular_atlas.png" -json "BIZUDPGothic-Regular_atlas.json" -dimensions 4096 4096 -charset "japanese_full.txt"
```

### 2. Generate Unity .asset (Python)
Run the bridge script. It reads the cmap from the TTF and the metrics from the JSON, then filters out missing glyphs to prevent `KeyNotFoundException` in Unity. 

```bash
python3 msdf_to_tmp_asset.py \
  --ttf "BIZUDPGothic-Regular.ttf" \
  --atlas-json "BIZUDPGothic-Regular_atlas.json" \
  --atlas-png "BIZUDPGothic-Regular_atlas.png" \
  --output "BIZUDPGothic-Regular SDF2.asset" \
  --font-guid <optional_hardcoded_guid>
```

### 3. Unity Batchmode Fix & Link (HeadlessBuilder.cs)
The Python script cannot execute Unity Editor APIs to create Materials or configure Texture Importer settings. Therefore, a final pass via Unity batch mode is required to:
1.  Set the imported PNG's `AlphaSource` to `FromGrayScale`.
2.  Disable compression and set Max Size (e.g., 4096).
3.  Create a Material using the `TextMeshPro/Distance Field` shader.
4.  Link the Texture and Material to the `.asset` file.

```csharp
    public static void FixTMPFontAsset()
    {
        string assetPath = "Assets/Fonts/BIZUDPGothic-Regular SDF2.asset";
        string pngPath = "Assets/Fonts/BIZUDPGothic-Regular_atlas.png";
        
        // 1. Texture Importer Setup
        TextureImporter importer = AssetImporter.GetAtPath(pngPath) as TextureImporter;
        if (importer != null) {
            importer.textureType = TextureImporterType.Default;
            importer.sRGBTexture = false;
            importer.alphaSource = TextureImporterAlphaSource.FromGrayScale;
            importer.alphaIsTransparency = false;
            importer.mipmapEnabled = false;
            importer.textureCompression = TextureImporterCompression.Uncompressed;
            importer.maxTextureSize = 4096;
            importer.SaveAndReimport();
        }

        Texture2D tex = AssetDatabase.LoadAssetAtPath<Texture2D>(pngPath);
        TMP_FontAsset fontAsset = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(assetPath);

        // 2. Material Creation & Linking
        Shader shader = Shader.Find("TextMeshPro/Distance Field");
        Material mat = new Material(shader);
        mat.name = fontAsset.name + " Material";
        mat.mainTexture = tex;

        fontAsset.atlasTextures = new Texture2D[] { tex };
        fontAsset.material = mat;
        
        AssetDatabase.AddObjectToAsset(mat, fontAsset);
        EditorUtility.SetDirty(fontAsset);
        AssetDatabase.SaveAssets();
    }
```

Execute this via CLI:
```bash
Unity -batchmode -nographics -quit -projectPath "." -executeMethod HeadlessBuilder.FixTMPFontAsset
```

## Applying to Scene
Once generated and fixed, the asset can be applied declaratively (YAML modification) or programmatically (via `mcp-unity` or custom Editor scripts). See `05_apply_tmp_font.md` for details on replacing `LiberationSans SDF`.
