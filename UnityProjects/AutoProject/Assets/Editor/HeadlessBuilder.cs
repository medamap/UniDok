using UnityEditor;
using UnityEngine;
using TMPro;

public class HeadlessBuilder
{
    public static void ImportTMP_And_FixFont()
    {
        Debug.Log("Executing Font Fix...");
        FixTMPFontAsset();
    }

    public static void FixTMPFontAsset()
    {
        string assetPath = "Assets/ExternalFonts/NotoSansJP_SDF.asset";
        string pngPath = "Assets/ExternalFonts/NotoSansJP_atlas.png";
        
        Debug.Log($"Fixing TMP Font Asset: {assetPath}");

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
        } else {
            Debug.LogError($"Texture Importer not found for {pngPath}");
        }

        Texture2D tex = AssetDatabase.LoadAssetAtPath<Texture2D>(pngPath);
        TMP_FontAsset fontAsset = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(assetPath);

        if (fontAsset != null && tex != null) {
            // 2. Material Creation & Linking
            Shader shader = Shader.Find("TextMeshPro/Distance Field");
            if (shader == null) {
                Debug.LogError("TextMeshPro/Distance Field shader not found! Ensure TMP Essentials are imported.");
                return;
            }
            Material mat = new Material(shader);
            mat.name = fontAsset.name + " Material";
            mat.mainTexture = tex;

            fontAsset.atlasTextures = new Texture2D[] { tex };
            fontAsset.material = mat;
            
            AssetDatabase.AddObjectToAsset(mat, fontAsset);
            EditorUtility.SetDirty(fontAsset);
            AssetDatabase.SaveAssets();
            Debug.Log("TMP Font Asset and Material successfully linked, and texture configured.");
        } else {
            Debug.LogError("Failed to load Texture2D or TMP_FontAsset.");
        }
    }
}
