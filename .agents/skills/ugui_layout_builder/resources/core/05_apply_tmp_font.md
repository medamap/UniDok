# Apply TMP Font Asset Programmatically or Declaratively

This situation template demonstrates how to assign a specifically generated TMP Font Asset (`.asset`) to a `TextMeshProUGUI` component in the Unity scene file directly via YAML, or programmatically via a script.

## Scenario

We have a custom SDF font asset, `BIZUDPGothic-Regular SDF2.asset` (with GUID `12055f0871c83493c84337f0540562f6`).
We want to assign it to an existing `TextMeshProUGUI` component in our scene, replacing the default `LiberationSans SDF` font.

## 1. Declarative Update (YAML Scene Mod)

A `TextMeshProUGUI` block in a `.unity` scene holds explicit references to the Font Asset and its internal Material object. Because the Material is usually a sub-asset under the font `.asset` file, we must provide the `fileID` of the sub-asset and the `guid` of the Font Asset.

**Target File**: `Assets/Scenes/SampleScene.unity`

```diff
  m_EditorClassIdentifier: Unity.TextMeshPro::TMPro.TextMeshProUGUI
  ...
- m_fontAsset: {fileID: 11400000, guid: 8f586378b4e144a9851e7b34d9b748ee, type: 2}
- m_sharedMaterial: {fileID: 2180264, guid: 8f586378b4e144a9851e7b34d9b748ee, type: 2}
+ m_fontAsset: {fileID: 11400000, guid: 12055f0871c83493c84337f0540562f6, type: 2}
+ m_sharedMaterial: {fileID: -8312689186162129307, guid: 12055f0871c83493c84337f0540562f6, type: 2}
```

*   `m_fontAsset`: The `fileID` is `11400000` (which is standard for ScriptableObject primary assets).
*   `m_sharedMaterial`: The `fileID` MUST match the ID of the `Material` sub-asset embedded inside the `.asset` file (this can be checked by opening the `.asset` file in a text editor and scanning for `--- !u!21 &`).

## 2. Programmatic Update (C# API)

If applying through batching code is preferred, Unity's `SerializedObject` or direct property injection handles the Material assignment automatically under the hood when setting the `font` property.

```csharp
using UnityEngine;
using UnityEditor;
using TMPro;

public class ApplyTMPFontHeadless
{
    public static void ApplyFont()
    {
        string scenePath = "Assets/Scenes/SampleScene.unity";
        string fontPath = "Assets/Fonts/BIZ_UDPGothic/BIZUDPGothic-Regular SDF2.asset";

        // Load the font asset
        TMP_FontAsset fontAsset = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(fontPath);
        
        // Open the scene and find the target Text component (pseudo-logic for identifying specific one)
        var scene = UnityEditor.SceneManagement.EditorSceneManager.OpenScene(scenePath);
        TextMeshProUGUI textComp = GameObject.Find("Text (TMP)").GetComponent<TextMeshProUGUI>();

        if (textComp != null && fontAsset != null)
        {
            // By simply assigning the font, Unity automatically updates the base internal sharedMaterial.
            textComp.font = fontAsset;
            EditorUtility.SetDirty(textComp);
            UnityEditor.SceneManagement.EditorSceneManager.SaveScene(scene);
        }
    }
}
```

## Note / Gotchas
*   If we manually modify YAML, and we set `m_sharedMaterial` incorrectly, the Text component might crash the Inspector (`NullReferenceException`) or render magenta boxes.
*   If `m_sharedMaterial: {fileID: 0}` is provided natively, Unity often manages to perform a recovery fallback in the editor, but this behavior shouldn't be strictly relied on for bare-metal builds.
