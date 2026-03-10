using UnityEngine;
using UnityEditor;
using System.Reflection;
using System;
using System.IO;
using TMPro;

public static class HeadlessBuilder
{
    public static void RestorePackages()
    {
        try
        {
            var assembly = Assembly.Load("NuGetForUnity");
            var type = assembly.GetType("NugetForUnity.PackageRestorer");
            var method = type.GetMethod("Restore", BindingFlags.Static | BindingFlags.Public);
            method.Invoke(null, new object[] { false });
            Debug.Log("NuGetForUnity restore executed successfully via reflection.");
        }
        catch (Exception e)
        {
            Debug.LogError("Failed to execute NuGetForUnity restore: " + e.Message);
        }
    }

    /// <summary>
    /// TMP フォントアセットを自動生成する。
    /// Usage: -executeMethod HeadlessBuilder.CreateTMPFontAsset
    /// </summary>
    public static void CreateTMPFontAsset()
    {
        try
        {
            string fontAssetPath = "Assets/Fonts/BIZ_UDPGothic/BIZUDPGothic-Regular.ttf";
            string charSetPath   = "Assets/Fonts/japanese_full.txt";
            string outputPath    = "Assets/Fonts/BIZ_UDPGothic/BIZUDPGothic-Regular SDF.asset";
            int    atlasWidth    = 4096;
            int    atlasHeight   = 4096;
            int    samplingSize  = 48;
            int    padding       = 9;

            Debug.Log($"[HeadlessBuilder] Loading font: {fontAssetPath}");
            Font font = AssetDatabase.LoadAssetAtPath<Font>(fontAssetPath);
            if (font == null)
            {
                Debug.LogError($"[HeadlessBuilder] Font not found: {fontAssetPath}");
                return;
            }

            string characters = File.ReadAllText(
                Path.Combine(Application.dataPath, "..", charSetPath));
            Debug.Log($"[HeadlessBuilder] Character set: {characters.Length} chars");

            TMP_FontAsset fontAsset = TMP_FontAsset.CreateFontAsset(
                font,
                samplingSize,
                padding,
                UnityEngine.TextCore.LowLevel.GlyphRenderMode.SDFAA,
                atlasWidth,
                atlasHeight
            );

            if (fontAsset == null)
            {
                Debug.LogError("[HeadlessBuilder] TMP_FontAsset.CreateFontAsset() returned null");
                return;
            }

            fontAsset.TryAddCharacters(characters, out string missingChars);
            if (!string.IsNullOrEmpty(missingChars))
                Debug.LogWarning($"[HeadlessBuilder] Missing chars ({missingChars.Length}): {missingChars.Substring(0, Math.Min(50, missingChars.Length))}...");

            AssetDatabase.CreateAsset(fontAsset, outputPath);

            if (fontAsset.atlasTextures != null)
            {
                foreach (var tex in fontAsset.atlasTextures)
                {
                    if (tex != null)
                        AssetDatabase.AddObjectToAsset(tex, fontAsset);
                }
            }

            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            Debug.Log($"[HeadlessBuilder] Font asset created: {outputPath}");
        }
        catch (Exception e)
        {
            Debug.LogError($"[HeadlessBuilder] CreateTMPFontAsset failed: {e}");
        }
    }

    /// <summary>
    /// Unity batchmode から TMP Essential Resources をインポートする。
    /// ⚠️ batchmode では Imports: total=0 になりファイルが生成されない（参考用）
    /// 代わりに Python スクリプト extract_tmp_essentials.py を使用すること。
    /// </summary>
    public static void ImportTMPEssentials()
    {
        try
        {
            string projectVersionPath = Path.Combine(Application.dataPath, "..", "ProjectSettings", "ProjectVersion.txt");
            string versionText = File.ReadAllText(projectVersionPath);
            string unityVersion = "";
            foreach (var line in versionText.Split('\n'))
            {
                if (line.StartsWith("m_EditorVersion:"))
                {
                    unityVersion = line.Replace("m_EditorVersion:", "").Trim();
                    break;
                }
            }
            Debug.Log($"[HeadlessBuilder] Detected Unity version: {unityVersion}");

            string secondaryInstallBasePath = "";
            string secondaryInstallJsonPath = Path.Combine(
                System.Environment.GetFolderPath(System.Environment.SpecialFolder.Personal),
                "Library", "Application Support", "UnityHub", "secondaryInstallPath.json"
            );
            if (File.Exists(secondaryInstallJsonPath))
            {
                string json = File.ReadAllText(secondaryInstallJsonPath);
                secondaryInstallBasePath = json.Trim('"', ' ', '\n', '\r');
                Debug.Log($"[HeadlessBuilder] Secondary install base: {secondaryInstallBasePath}");
            }

            string relPackagePath = Path.Combine(
                unityVersion, "Unity.app", "Contents", "Resources",
                "PackageManager", "BuiltInPackages", "com.unity.ugui",
                "Package Resources", "TMP Essential Resources.unitypackage"
            );

            string[] candidateBases = {
                secondaryInstallBasePath,
                "/Applications/Unity/Hub/Editor"
            };

            string packagePath = null;
            foreach (var baseDir in candidateBases)
            {
                if (string.IsNullOrEmpty(baseDir)) continue;
                string candidate = Path.Combine(baseDir, relPackagePath);
                if (File.Exists(candidate))
                {
                    packagePath = candidate;
                    break;
                }
            }

            if (packagePath == null)
            {
                Debug.LogError($"[HeadlessBuilder] TMP Essential Resources.unitypackage not found for version: {unityVersion}");
                return;
            }

            Debug.Log($"[HeadlessBuilder] Importing TMP Essential Resources from: {packagePath}");
            AssetDatabase.ImportPackage(packagePath, false);
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            Debug.Log("[HeadlessBuilder] TMP Essential Resources imported successfully.");
        }
        catch (Exception e)
        {
            Debug.LogError($"[HeadlessBuilder] ImportTMPEssentials failed: {e.Message}");
        }
    }

    /// <summary>
    /// Pythonスクリプトで生成したTMPフォントアセット（SDF2.asset）に、
    /// アトラステクスチャとSDFマテリアルを正しく紐付け、サブアセットのクリーンアップを行う。
    /// </summary>
    public static void FixTMPFontAsset()
    {
        try
        {
            string fontDir = "Assets/Fonts/BIZ_UDPGothic";
            string assetPath = $"{fontDir}/BIZUDPGothic-Regular SDF2.asset";
            string pngPath = $"{fontDir}/BIZUDPGothic-Regular_atlas.png";
            
            Debug.Log($"[HeadlessBuilder] Fixing TMP Font Asset: {assetPath}");

            // 1. テクスチャの設定を変更（AlphaSource を FromGrayScale に設定し、非圧縮にする）
            TextureImporter importer = AssetImporter.GetAtPath(pngPath) as TextureImporter;
            if (importer != null)
            {
                importer.textureType = TextureImporterType.Default;
                importer.sRGBTexture = false;
                importer.alphaSource = TextureImporterAlphaSource.FromGrayScale;
                importer.alphaIsTransparency = false;
                importer.mipmapEnabled = false;
                importer.textureCompression = TextureImporterCompression.Uncompressed;
                importer.maxTextureSize = 4096;
                importer.SaveAndReimport();
                Debug.Log($"[HeadlessBuilder] Reimported Atlas texture with proper SDF settings: {pngPath}");
            }

            Texture2D tex = AssetDatabase.LoadAssetAtPath<Texture2D>(pngPath);
            if (tex == null)
            {
                Debug.LogError($"[HeadlessBuilder] Atlas texture not found at {pngPath}");
                return;
            }

            TMP_FontAsset fontAsset = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(assetPath);
            if (fontAsset == null)
            {
                Debug.LogError($"[HeadlessBuilder] Font Asset not found at {assetPath}");
                return;
            }

            // 2. YAMLで空生成されてしまったインラインのTexture2Dなどをクリーンアップ
            var allAssets = AssetDatabase.LoadAllAssetsAtPath(assetPath);
            foreach (var asset in allAssets)
            {
                if (asset is Texture2D || asset is Material)
                {
                    if (asset != fontAsset)
                    {
                        UnityEngine.Object.DestroyImmediate(asset, true);
                    }
                }
            }

            // 3. マテリアルを生成し、メインテクスチャにアトラスPNGを割り当て
            Shader shader = Shader.Find("TextMeshPro/Distance Field");
            if (shader == null)
            {
                Debug.LogError("[HeadlessBuilder] TextMeshPro/Distance Field shader not found!");
                return;
            }

            Material mat = new Material(shader);
            mat.name = fontAsset.name + " Material";
            mat.mainTexture = tex;

            // 4. フォントアセットに反映
            fontAsset.atlasTextures = new Texture2D[] { tex };
            fontAsset.material = mat;
            
            // マテリアルをサブアセットとして保存
            AssetDatabase.AddObjectToAsset(mat, fontAsset);

            EditorUtility.SetDirty(fontAsset);
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();

            Debug.Log("[HeadlessBuilder] FixTMPFontAsset completed successfully.");
        }
        catch (Exception e)
        {
            Debug.LogError($"[HeadlessBuilder] FixTMPFontAsset failed: {e}");
        }
    }
}
