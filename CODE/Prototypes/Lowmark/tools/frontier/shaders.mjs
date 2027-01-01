const viewBlock = `
struct View {
 projection: mat4x4f,
 planes: array<vec4f, 6>,
 eyeTime: vec4f,
};
struct Instance { origin: vec4f, motion: vec4f };
struct Mesh { bounds: vec4f, pose: vec4u };
@group(0) @binding(0) var<uniform> view: View;
`;

export const render = viewBlock + `
@group(0) @binding(1) var finish: texture_2d_array<f32>;
@group(0) @binding(2) var surfaceSampler: sampler;
@group(0) @binding(3) var<storage, read> matrices: array<mat4x4f>;
@group(1) @binding(0) var<storage, read> instances: array<Instance>;
@group(1) @binding(1) var<uniform> mesh: Mesh;
@group(1) @binding(2) var<storage, read> blended: array<mat4x4f>;

struct Attributes {
 @location(0) position: vec3f,
 @location(1) normal: vec3f,
 @location(2) colour: vec3f,
 @location(3) uv: vec2f,
 @location(4) layer: f32,
};
struct Varyings {
 @builtin(position) clip: vec4f,
 @location(0) world: vec3f,
 @location(1) normal: vec3f,
 @location(2) colour: vec3f,
 @location(3) uv: vec2f,
 @location(4) @interpolate(flat) layer: i32,
};

fn output(a: Attributes, p: vec3f, n: vec3f) -> Varyings {
 var result: Varyings;
 result.clip = view.projection * vec4f(p, 1.0);
 result.world = p;
 result.normal = n;
 result.colour = a.colour;
 result.uv = a.uv;
 result.layer = i32(a.layer);
 return result;
}

@vertex fn solid(a: Attributes, @builtin(instance_index) index: u32) -> Varyings {
 let v = instances[index];
 return output(a, a.position + v.origin.xyz, a.normal);
}

fn rotateY(v: vec3f, c: f32, s: f32) -> vec3f {
 return vec3f(v.x * c + v.z * s, v.y, v.z * c - v.x * s);
}

fn skin(a: Attributes, weights: vec4f, packed: vec4u, index: u32, resolveFirst: bool) -> Varyings {
 let v = instances[index];
 let phase = v.motion.z;
 let clip = u32(v.motion.w);
 let time = view.eyeTime.w;
 let fraction = fract(phase + time * select(0.49, 1.2, clip == 1u)) * f32(mesh.pose.z);
 let tick = u32(fraction);
 let nextTick = (tick + 1u) % mesh.pose.z;
 let offset = mesh.pose.x + clip * mesh.pose.y * mesh.pose.z;
 let poseA = offset + tick * mesh.pose.y;
 let poseB = offset + nextTick * mesh.pose.y;
 var p = vec3f(0.0);
 var n = vec3f(0.0);
 for (var j = 0u; j < 4u; j++) {
  let joint = packed[j];
  if (resolveFirst) {
   let m = blended[index * mesh.pose.y + joint];
   p += weights[j] * (m * vec4f(a.position, 1.0)).xyz;
   n += weights[j] * (m * vec4f(a.normal, 0.0)).xyz;
  } else {
   let aM = matrices[poseA + joint];
   let bM = matrices[poseB + joint];
   p += weights[j] * mix((aM * vec4f(a.position, 1.0)).xyz, (bM * vec4f(a.position, 1.0)).xyz, fract(fraction));
   n += weights[j] * mix((aM * vec4f(a.normal, 0.0)).xyz, (bM * vec4f(a.normal, 0.0)).xyz, fract(fraction));
  }
 }
 let step = select(0.0, sin(time * 0.8 + phase * 6.2831853) * 2.5, clip == 1u);
 let turn = v.origin.w + select(0.0, 3.1415927, clip == 1u && cos(time * 0.8 + phase * 6.2831853) < 0.0);
 let offsetXZ = step * v.motion.xy;
 let anchor = v.origin.xyz + vec3f(offsetXZ.x, 0.0, offsetXZ.y);
 var result = output(a, rotateY(p, cos(turn), sin(turn)) + anchor, rotateY(n, cos(turn), sin(turn)));
 result.colour *= mix(vec3f(.7,.8,1.02), vec3f(1.12,1.04,.89), phase);
 return result;
}

@vertex fn actor(a: Attributes, @location(5) weights: vec4f, @location(6) joints: vec4u,
 @builtin(instance_index) index: u32) -> Varyings {
 return skin(a, weights, joints, index, false);
}

@vertex fn resolvedActor(a: Attributes, @location(5) weights: vec4f, @location(6) joints: vec4u,
 @builtin(instance_index) index: u32) -> Varyings {
 return skin(a, weights, joints, index, true);
}

@fragment fn shade(v: Varyings) -> @location(0) vec4f {
 let albedo = textureSample(finish, surfaceSampler, v.uv, v.layer);
 if (albedo.a < .38) { discard; }
 let sun = max(0.0, dot(normalize(v.normal), normalize(vec3f(-.6, .9, .45))));
 let daylight = .58 + .17 * sin(view.eyeTime.w * .48);
 let ambient = vec3f(.41, .42, .45);
 let illumination = ambient + sun * daylight * vec3f(1.0, .94, .79);
 let beacon = distance(v.world, vec3f(-6.0, 2.0, 21.0));
 let effect = vec3f(.37,.16,.045) * exp(-beacon * .24) * (.8 + .2 * sin(view.eyeTime.w * 8.3));
 let fog = 1.0 - exp(-distance(v.world, view.eyeTime.xyz) * .0064);
 let coloured = clamp(mix(v.colour * albedo.rgb * (illumination + effect), vec3f(.22,.29,.33), fog), vec3f(0.0), vec3f(1.0));
 return vec4f(pow(coloured, vec3f(1.0 / 2.2)), 1.0);
}
`;

const indirectBlock = `
struct Indirect {
 indexCount: u32,
 count: atomic<u32>,
 firstIndex: u32,
 vertexOffset: i32,
 firstInstance: u32,
};
`;

export const cull = viewBlock + indirectBlock + `
@group(1) @binding(0) var<storage, read> source: array<Instance>;
@group(1) @binding(1) var<storage, read_write> outputList: array<Instance>;
@group(1) @binding(2) var<uniform> mesh: Mesh;
@group(1) @binding(3) var<storage, read_write> indirect: Indirect;

@compute @workgroup_size(64) fn compact(@builtin(global_invocation_id) id: vec3u) {
 if (id.x >= arrayLength(&source)) { return; }
 let item = source[id.x];
 let c = item.origin.xyz + mesh.bounds.xyz;
 for (var k = 0u; k < 6u; k++) {
  if (dot(view.planes[k], vec4f(c, 1.0)) < -mesh.bounds.w - .001) { return; }
 }
 let slot = atomicAdd(&indirect.count, 1u);
 outputList[slot] = item;
}
`;

export const blend = viewBlock + indirectBlock + `
@group(0) @binding(3) var<storage, read> matrices: array<mat4x4f>;
@group(1) @binding(0) var<storage, read> visible: array<Instance>;
@group(1) @binding(1) var<storage, read_write> resolved: array<mat4x4f>;
@group(1) @binding(2) var<uniform> mesh: Mesh;
@group(1) @binding(3) var<storage, read_write> indirect: Indirect;

@compute @workgroup_size(16, 4) fn pose(@builtin(global_invocation_id) id: vec3u) {
 if (id.x >= mesh.pose.y || id.y >= atomicLoad(&indirect.count)) {return;}
 let data = visible[id.y].motion;
 let clip = u32(data.w);
 let fraction = fract(data.z + view.eyeTime.w * select(0.49, 1.2, clip == 1u)) * f32(mesh.pose.z);
 let tick = u32(fraction);
 let nextTick = (tick + 1u) % mesh.pose.z;
 let offset = mesh.pose.x + clip * mesh.pose.y * mesh.pose.z + id.x;
 let a = matrices[offset + tick * mesh.pose.y];
 let b = matrices[offset + nextTick * mesh.pose.y];
 let t = fract(fraction);
 resolved[id.y * mesh.pose.y + id.x] = mat4x4f(mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t), mix(a[3], b[3], t));
}
`;
