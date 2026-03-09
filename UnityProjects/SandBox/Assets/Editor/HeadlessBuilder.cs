using UnityEngine;
using UnityEditor;
using System.Reflection;
using System;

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
}
