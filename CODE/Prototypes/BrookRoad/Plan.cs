using System.Globalization;
static class Plan {
    public static readonly (float x,float z)[] Route;
    static readonly List<float[]> blocks=new();
    public static readonly Dictionary<string,(float x,float z)> Points=new();
    static Plan(){
        var route=new List<(float,float)>();
        foreach(var line in File.ReadLines(".work/plan.tsv")){
            var row=line.Split(' ');
            var p=row.Skip(1).Select(x=>float.Parse(x,CultureInfo.InvariantCulture)).ToArray();
            if(row[0]=="path")route.Add((p[0],p[1]));
            else if(row[0]=="block")blocks.Add(p);
            else Points.Add(row[0],World(p[0],p[1]));
        }
        Route=route.ToArray();
    }
    const float K=.7071067811865475f;
    public static (float x,float z) World(float u,float v)=>((259+u-v)*K,(417+u+v)*K);
    public static (float u,float v) UV(float x,float z)=>((x+z)*K-338,(z-x)*K-79);
    public static bool InTown(float u,float v){
        if(Math.Abs(u)>90||v< -65||v>84)return false;
        if(v>67)return Math.Abs(u)<3.45f;
        foreach(var b in blocks)if(Math.Abs(u-b[0])<=b[2]&&Math.Abs(v-b[1])<=b[3])return false;
        return true;
    }
}
