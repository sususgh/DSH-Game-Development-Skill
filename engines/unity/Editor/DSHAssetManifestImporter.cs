// Place under Assets/Editor/DSHAssetManifestImporter.cs.
// Run from Unity Editor menu: DSH/Import Assets From Manifest.
using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

[Serializable]
public class DSHAssetManifest {
    public DSHAssetEntry[] assets;
}
[Serializable]
public class DSHAssetEntry {
    public string name;
    public string path;
    public string format;
}

public static class DSHAssetManifestImporter {
    [MenuItem("DSH/Import Assets From Manifest")]
    public static void ImportFromManifest() {
        string manifestPath = Environment.GetEnvironmentVariable("DSH_GAME_ASSET_MANIFEST");
        if (string.IsNullOrWhiteSpace(manifestPath))
            manifestPath = Path.GetFullPath("pipelines/manifests/survival_asset_manifest.json");
        if (!File.Exists(manifestPath))
            throw new FileNotFoundException("DSH asset manifest not found", manifestPath);

        var manifest = JsonUtility.FromJson<DSHAssetManifest>(File.ReadAllText(manifestPath));
        if (manifest == null || manifest.assets == null)
            throw new InvalidDataException("Manifest has no assets array.");

        string projectRoot = Path.GetFullPath(".");
        string destination = Path.Combine(projectRoot, "Assets", "Imported", "DSH");
        Directory.CreateDirectory(destination);
        foreach (var asset in manifest.assets) {
            if (string.IsNullOrWhiteSpace(asset.path))
                throw new InvalidDataException("Manifest entry has no path.");
            string source = Path.GetFullPath(Path.Combine(Path.GetDirectoryName(manifestPath), asset.path));
            string prefix = Path.GetFullPath(Path.GetDirectoryName(manifestPath)) + Path.DirectorySeparatorChar;
            if (!source.StartsWith(prefix, StringComparison.OrdinalIgnoreCase))
                throw new InvalidDataException("Asset path escapes manifest directory: " + source);
            if (!File.Exists(source))
                throw new FileNotFoundException("Asset file missing", source);
            string target = Path.Combine(destination, Path.GetFileName(source));
            if (File.Exists(target))
                throw new IOException("Refusing to overwrite existing asset: " + target);
            File.Copy(source, target);
        }
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        Debug.Log("DSH asset manifest import completed. Review imported assets in Assets/Imported/DSH.");
    }
}
