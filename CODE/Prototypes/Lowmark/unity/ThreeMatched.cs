// Matched comparison player: renders the GLB exported from the Three.js client
// at the same camera plates with one shadowed sun, ambient and fog, and records
// frame times per view. Arguments: -matched-out <csv> -matched-seconds <s>.
using System;
using System.Collections;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;

public sealed class ThreeMatched : MonoBehaviour
{
    [Serializable] public struct Plate { public string name; public GameObject scene; public Vector3 focus; public float distance, yaw, pitch, fov; }
    public Plate[] plates;
    public Camera cam;

    static string Arg(string name, string fallback)
    {
        var a = Environment.GetCommandLineArgs();
        for (int i = 0; i < a.Length - 1; i++) if (a[i] == name) return a[i + 1];
        return fallback;
    }

    IEnumerator Start()
    {
        QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1;
        string output = Arg("-matched-out", "matched.csv");
        float seconds = float.Parse(Arg("-matched-seconds", "8"), CultureInfo.InvariantCulture);
        var csv = new StringBuilder();
        if (!File.Exists(output)) csv.AppendLine("engine,device,width,height,view,frames,fps_mean,frame_ms_median,frame_ms_p95,frame_ms_max");
        foreach (var p in plates)
        {
            foreach (var q in plates) q.scene.SetActive(q.scene == p.scene);
            // Three.js plate: focus + (d sin(yaw) cos(pitch), d sin(pitch), d cos(yaw) cos(pitch)); glTF import mirrors x.
            float v = p.pitch * Mathf.Deg2Rad;
            var offset = new Vector3(p.distance * Mathf.Sin(p.yaw) * Mathf.Cos(v), p.distance * Mathf.Sin(v), p.distance * Mathf.Cos(p.yaw) * Mathf.Cos(v));
            var focus = new Vector3(-p.focus.x, p.focus.y, p.focus.z);
            cam.transform.position = focus + new Vector3(-offset.x, offset.y, offset.z);
            cam.transform.LookAt(focus);
            cam.fieldOfView = p.fov;
            float warm = Time.realtimeSinceStartup + 3;
            while (Time.realtimeSinceStartup < warm) yield return null;
            var times = new System.Collections.Generic.List<float>();
            float end = Time.realtimeSinceStartup + seconds, last = Time.realtimeSinceStartup;
            while (Time.realtimeSinceStartup < end)
            {
                yield return null;
                float now = Time.realtimeSinceStartup; times.Add((now - last) * 1000); last = now;
            }
            times.Sort();
            float sum = 0; foreach (var t in times) sum += t;
            ScreenCapture.CaptureScreenshot(Path.ChangeExtension(output, null) + $"-{p.name}-{Screen.width}x{Screen.height}.png");
            csv.AppendLine(string.Join(",", "unity", SystemInfo.graphicsDeviceName.Replace(',', ' '), Screen.width, Screen.height, p.name, times.Count,
                (1000 * times.Count / sum).ToString("F1", CultureInfo.InvariantCulture), times[times.Count / 2].ToString("F2", CultureInfo.InvariantCulture),
                times[(int)(times.Count * .95f)].ToString("F2", CultureInfo.InvariantCulture), times[times.Count - 1].ToString("F2", CultureInfo.InvariantCulture)));
            yield return null;
        }
        File.AppendAllText(output, csv.ToString());
        Debug.Log("CAELMOR_MATCHED_DONE " + SystemInfo.graphicsDeviceName);
        Application.Quit();
    }
}
