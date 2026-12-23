// Builds the matched comparison player from GLBs exported by tools/export.mjs.
// Runs from tools/unity-matched.ps1, which copies this folder into a disposable
// Assets/__ThreeMatched directory and removes it afterwards.
using System;
using System.IO;
using System.Linq;
using Newtonsoft.Json.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

static class ThreeMatchedBuild
{
    const string Dir = "Assets/__ThreeMatched";
    public static void Build()
    {
        string output = Environment.GetEnvironmentVariable("MATCHED_OUT");
        var views = JArray.Parse(File.ReadAllText(Dir + "/views.json"));
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var cam = new GameObject("Camera").AddComponent<Camera>();
        cam.renderingPath = RenderingPath.Forward; cam.nearClipPlane = .082f; cam.farClipPlane = 288;
        cam.clearFlags = CameraClearFlags.SolidColor;
        // Three.js afternoon preset: sun 0xffe2b3 at (-37,49,22) toward origin, hemisphere 0xe0eeff/0xb79c82, FogExp2 0xadc4ce.
        var sun = new GameObject("Sun").AddComponent<Light>();
        sun.type = LightType.Directional; sun.color = new Color32(0xff, 0xe2, 0xb3, 0xff); sun.intensity = 1.3f;
        sun.shadows = LightShadows.Soft; sun.shadowResolution = LightShadowResolution.High;
        sun.transform.rotation = Quaternion.LookRotation(-new Vector3(37, 49, 22).normalized);
        QualitySettings.shadowDistance = 72; QualitySettings.shadowCascades = 1; QualitySettings.antiAliasing = 4;
        RenderSettings.ambientMode = AmbientMode.Trilight;
        RenderSettings.ambientSkyColor = new Color32(0xe0, 0xee, 0xff, 0xff) * .9f;
        RenderSettings.ambientEquatorColor = new Color32(0xc8, 0xc4, 0xbc, 0xff) * .9f;
        RenderSettings.ambientGroundColor = new Color32(0xb7, 0x9c, 0x82, 0xff) * .9f;
        RenderSettings.fog = true; RenderSettings.fogMode = FogMode.ExponentialSquared;
        RenderSettings.fogColor = new Color32(0xad, 0xc4, 0xce, 0xff); RenderSettings.fogDensity = .0108f;
        cam.backgroundColor = new Color32(0xc7, 0xd4, 0xce, 0xff);
        var harness = new GameObject("Matched harness").AddComponent<ThreeMatched>();
        harness.cam = cam;
        harness.plates = views.Select(v => {
            string glb = Dir + "/" + (string)v["name"] + ".glb";
            var asset = AssetDatabase.LoadAssetAtPath<GameObject>(glb) ?? throw new IOException("GLB did not import: " + glb);
            var placed = (GameObject)PrefabUtility.InstantiatePrefab(asset, scene);
            foreach (var r in placed.GetComponentsInChildren<MeshRenderer>()) { r.shadowCastingMode = ShadowCastingMode.On; r.receiveShadows = true; }
            int tris = placed.GetComponentsInChildren<MeshFilter>().Sum(f => f.sharedMesh ? (int)(f.sharedMesh.triangles.Length / 3) : 0);
            Debug.Log($"CAELMOR_MATCHED_SCENE {v["name"]} renderers={placed.GetComponentsInChildren<MeshRenderer>().Length} triangles={tris}");
            var p = v["plate"];
            return new ThreeMatched.Plate { name = (string)v["name"], scene = placed, focus = new Vector3((float)p[0], (float)p[1], (float)p[2]), distance = (float)p[3], yaw = (float)p[4], pitch = (float)p[5], fov = (float)p[6] };
        }).ToArray();
        string path = Dir + "/ThreeMatched.unity";
        if (!EditorSceneManager.SaveScene(scene, path)) throw new IOException("Cannot save scene");
        var result = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { path }, locationPathName = Path.Combine(output, "ThreeMatched.exe"), target = BuildTarget.StandaloneWindows64, options = BuildOptions.None });
        if (result.summary.result != BuildResult.Succeeded) throw new InvalidOperationException("Build failed");
        Debug.Log("CAELMOR_MATCHED_BUILT");
    }
}
