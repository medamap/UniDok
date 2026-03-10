using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using TMPro;

public class SceneGenerator
{
    public static void GenerateMainScene()
    {
        Debug.Log("Generating Main Scene...");
        
        // 1. Create a new Scene
        var newScene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        
        // 2. Camera
        GameObject cameraGO = new GameObject("Main Camera");
        Camera cam = cameraGO.AddComponent<Camera>();
        cameraGO.tag = "MainCamera";
        
        // 3. Event System
        GameObject eventSystemGO = new GameObject("EventSystem");
        eventSystemGO.AddComponent<EventSystem>();
        eventSystemGO.AddComponent<InputSystemUIInputModule>();
        
        // 4. Canvas
        GameObject canvasGO = new GameObject("Canvas");
        Canvas canvas = canvasGO.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        CanvasScaler scaler = canvasGO.AddComponent<CanvasScaler>();
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(1920, 1080);
        canvasGO.AddComponent<GraphicRaycaster>();
        
        // 5. Panel (Background)
        GameObject panelGO = new GameObject("Panel");
        panelGO.transform.SetParent(canvasGO.transform, false);
        Image panelImage = panelGO.AddComponent<Image>();
        panelImage.color = new Color(0.1f, 0.1f, 0.1f, 1f); // Dark background
        RectTransform panelRect = panelGO.GetComponent<RectTransform>();
        panelRect.anchorMin = Vector2.zero;
        panelRect.anchorMax = Vector2.one;
        panelRect.offsetMin = Vector2.zero;
        panelRect.offsetMax = Vector2.zero;
        
        // 6. TextMeshPro Text
        GameObject textGO = new GameObject("WelcomeText");
        textGO.transform.SetParent(panelGO.transform, false);
        TextMeshProUGUI tmpText = textGO.AddComponent<TextMeshProUGUI>();
        tmpText.text = "Hello UniDok! これはCLIからの自動生成テストです。";
        tmpText.alignment = TextAlignmentOptions.Center;
        tmpText.fontSize = 64;
        
        // Load the Japanese Font Asset we built
        TMP_FontAsset fontAsset = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>("Assets/ExternalFonts/NotoSansJP_SDF.asset");
        if (fontAsset != null) {
            tmpText.font = fontAsset;
        } else {
            Debug.LogError("Error: Could not load NotoSansJP_SDF.asset");
        }
        
        RectTransform textRect = textGO.GetComponent<RectTransform>();
        textRect.sizeDelta = new Vector2(1200, 200);
        textRect.anchoredPosition = new Vector2(0, 300);

        // 7. Dropdown (TMP) for later YAML extraction
        GameObject dropdownGO = DefaultControls.CreateDropdown(new DefaultControls.Resources());
        dropdownGO.name = "SampleDropdown";
        dropdownGO.transform.SetParent(panelGO.transform, false);
        RectTransform dropdownRect = dropdownGO.GetComponent<RectTransform>();
        dropdownRect.anchoredPosition = new Vector2(0, 100);
        dropdownRect.sizeDelta = new Vector2(400, 60);
        
        // Replace legacy text with TMP Dropdown
        GameObject tmpDropdownGO = new GameObject("TMP_SampleDropdown");
        tmpDropdownGO.transform.SetParent(panelGO.transform, false);
        TMP_Dropdown tmpDropdown = tmpDropdownGO.AddComponent<TMP_Dropdown>();
        RectTransform tmpDropdownRect = tmpDropdownGO.GetComponent<RectTransform>();
        tmpDropdownRect.anchoredPosition = new Vector2(0, 0);
        tmpDropdownRect.sizeDelta = new Vector2(400, 60);

        // 8. Scroll View for later YAML extraction
        GameObject scrollGO = DefaultControls.CreateScrollView(new DefaultControls.Resources());
        scrollGO.name = "SampleScrollView";
        scrollGO.transform.SetParent(panelGO.transform, false);
        RectTransform scrollRect = scrollGO.GetComponent<RectTransform>();
        scrollRect.anchoredPosition = new Vector2(0, -200);
        scrollRect.sizeDelta = new Vector2(600, 300);

        // 9. Save Scene
        if (!AssetDatabase.IsValidFolder("Assets/Scenes")) {
            AssetDatabase.CreateFolder("Assets", "Scenes");
        }
        
        bool success = EditorSceneManager.SaveScene(newScene, "Assets/Scenes/Main.unity");
        if (success) {
            Debug.Log("Main Scene successfully saved to Assets/Scenes/Main.unity");
        } else {
            Debug.LogError("Failed to save Main Scene.");
        }
    }
}
