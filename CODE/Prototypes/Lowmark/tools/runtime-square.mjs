// Benchmark-only changes to the Greyharrow square generator. Match the current
// source exactly and keep material construction, vertex arrays and RNG calls.
export async function routeSquareSlices(context) {
 async function transform(route, edit) {
  const response = await route.fetch();
  let source = (await response.text()).replace(/\r\n/g, '\n');
  const replace = (before, after) => {
   if (source.split(before).length !== 2) throw new Error('Square trial source changed at ' + before);
   source = source.replace(before, after);
  };
  try {edit(replace, source)} catch (error) {await route.abort(); throw error}
  await route.fulfill({response, body: source});
 }
 await context.route('**/kit/crowd.js', route => transform(route, (replace, source) => {
  const start = source.indexOf('export function bake(');
  const end = source.indexOf('\n// The character kit', start);
  if (start < 0 || end < 0) throw new Error('Square trial could not find the authored crowd baker');
  const original = source.slice(start, end);
  const generator = original.replace('export function bake(', 'export function* bakeSquareSlices(')
   .replace('  });\n }\n const group', '  });\n  yield;\n }\n const group')
   .replace('  group.add(mesh);', '  group.add(mesh);\n  yield;');
  if (generator.split('yield;').length !== 3) throw new Error('Square trial crowd-bake slices did not match');
  replace(original, original + '\n' + generator);
 }));
 await context.route('**/locations/greyharrow/square.js', route => transform(route, (replace, source) => {
  replace("import {bake, pose, dress}", "import {bakeSquareSlices, pose, dress}");
  replace(" const k = mesher(808,", " yield;\n const k = mesher(808,");
  for (const comment of [
   '// Everyday:', "// The square's old lime tree", '// Between market days:',
   '// The lower square:', '// ---- Gatherings:', '// Rope Day preparation:',
   '// Crowd at the well:', '// Market traffic at the stalls:', '// Square lanterns on posts',
  ]) replace(' ' + comment, ' yield;\n ' + comment);
  for (const line of source.split(/\r?\n/).filter(line => /^ dress\(/.test(line))) replace(line, line + '\n yield;');
  replace(" const crowd = add(bake(people, 'Square gatherings'));", " yield;\n const crowd = add(yield* bakeSquareSlices(people, 'Square gatherings'));\n yield;");
 }));
}

// The Brookhollow control already yields during household construction. This
// follows the work into recoloring and the per-quarter merges.
export async function routeBrookhollowSlices(context) {
 await context.route('**/kit/crowd.js', async route => {
  const response = await route.fetch();
  const source = (await response.text()).replace(/\r\n/g, '\n');
  const start = source.indexOf('export function bakeZones(');
  const end = source.indexOf('\n// Postures', start);
  if (start < 0 || end < 0) {await route.abort(); return}
  const generator = source.slice(start, end).replace('export function bakeZones(', 'export function* bakeZoneSlices(')
   .replace('  });\n }\n const out', '  });\n  yield;\n }\n const out')
   .replace('out.push(o)}', 'out.push(o); yield}');
  if (generator.split('yield').length !== 3) {await route.abort(); return}
  await route.fulfill({response, body: source + '\n' + generator});
 });
 await context.route('**/locations/brookhollow/location.js', async route => {
  const response = await route.fetch();
  let source = await response.text();
  const changes = [
   ['dress, bakeZones, walkable', 'dress, bakeZoneSlices, walkable'],
   ['households = bakeZones(', 'households = yield* bakeZoneSlices('],
   ['  // Working yards behind and between', '  yield;\n  // Working yards behind and between'],
   ['  // Caught wrack: against', '  yield;\n  // Caught wrack: against'],
   ['  // Guide rope along the central lane', '  yield;\n  // Guide rope along the central lane'],
   ["  // The shelter's forecourt:", "  yield;\n  // The shelter's forecourt:"],
  ];
  for (const [before, after] of changes) {
   if (source.split(before).length !== 2) {await route.abort(); return}
   source = source.replace(before, after);
  }
  await route.fulfill({response, body: source});
 });
}
