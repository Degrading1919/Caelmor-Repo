// Eye over MCP: a minimal stdio MCP server (JSON-RPC 2.0, newline-delimited)
// exposing tools/eye.mjs commands as tools, so an agent can open, play and look
// at the running game. Screenshots come back as image content. No dependencies
// beyond playwright-core (already used by the other tools).
// Not registered anywhere by default; see FRAMEWORK.md "In-game viewer" for the
// `claude mcp add` line. Environment: TRIAL_RUN (test) and LOWMARK_PORT of a running host.
import {readFileSync} from 'node:fs';
import {dirname, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
process.chdir(resolve(dirname(fileURLToPath(import.meta.url)), '..'));   // harness paths are relative to the prototype
const {Eye} = await import('./eye.mjs');
const eye = new Eye();

const S = (props, req = []) => ({type: 'object', properties: props, required: req});
const str = d => ({type: 'string', description: d});
const TOOLS = [
 ['eye_open', 'Open the game in a fresh browser session (fresh identity unless id is a seeded test guid). query defaults to "?auto" (skips title and creation); "?review" hides the HUD; "?" alone shows the title screen.', S({query: str('URL query, e.g. ?auto'), id: str('seeded test identity guid (32 hex)'), size: str('WxH, default 1600x900')}), a => ['open', [a.query ?? '?auto', a.id && 'id=' + a.id, a.size && 'size=' + a.size].filter(v => v != null)]],
 ['eye_goto', 'Walk the player to a location id (whisperflow, brookhollow, greyharrow) or "x,z" world metres, via the server path. ghost=true moves only the camera there.', S({to: str('location id or x,z'), ghost: {type: 'boolean'}}, ['to']), a => ['goto', [a.to, a.ghost ? 'ghost' : '']]],
 ['eye_camera', 'Set the gameplay camera: yaw (radians), pitch (degrees 12-68), zoom (metres 3.3-12). Omit any to keep it.', S({yaw: {type: 'number'}, pitch: {type: 'number'}, zoom: {type: 'number'}}), a => ['camera', [[a.yaw ?? '-', a.pitch ?? '-', a.zoom ?? '-'].join(',')]]],
 ['eye_click', 'Left-click a screen point "x,y" or an entity id or name (from eye_state near).', S({at: str('x,y or entity id')}, ['at']), a => ['click', [a.at]]],
 ['eye_rightclick', 'Right-click a screen point or entity; opens the game\'s Choose option menu.', S({at: str('x,y or entity id')}, ['at']), a => ['rightclick', [a.at]]],
 ['eye_hover', 'Move the mouse over a point or entity and return the hover text.', S({at: str('x,y or entity id')}, ['at']), a => ['hover', [a.at]]],
 ['eye_menu', 'Choose the entry of the open Choose option menu whose text contains option.', S({option: str('e.g. Talk-to')}, ['option']), a => ['menu', String(a.option).split(/\s+/)]],
 ['eye_key', 'Press a key (Playwright key name, e.g. Escape, Space, 1).', S({key: str('key')}, ['key']), a => ['key', [a.key]]],
 ['eye_type', 'Type text into the focused element.', S({text: str('text')}, ['text']), a => ['type', String(a.text).split(/\s+/)]],
 ['eye_wait', 'Wait milliseconds, or "settle" until streaming is idle.', S({ms: str('milliseconds or settle')}), a => ['wait', [a.ms ?? 'settle']]],
 ['eye_shot', 'Take a screenshot (also saved to .work/eye/<name>.png) and return it as an image.', S({name: str('file name')}), a => ['shot', [a.name || 'mcp-' + Date.now()]]],
 ['eye_state', 'Player position, quest stage, open panel, hover text, open menu, camera and nearby things with their options.', S({}), () => ['state', []]],
 ['eye_eval', 'Evaluate a JavaScript expression in the page (inspection only; window.lab is the client).', S({expr: str('expression')}, ['expr']), a => ['eval', [a.expr]]],
 ['eye_quit', 'Close the browser session.', S({}), () => ['quit', []]],
];
const byName = Object.fromEntries(TOOLS.map(t => [t[0], t]));

function reply(id, result) {process.stdout.write(JSON.stringify({jsonrpc: '2.0', id, result}) + '\n')}
function fail(id, code, message) {process.stdout.write(JSON.stringify({jsonrpc: '2.0', id, error: {code, message}}) + '\n')}

async function call(name, args) {
 const t = byName[name];
 if (!t) throw Object.assign(new Error('unknown tool ' + name), {code: -32602});
 const [cmd, list] = t[3](args || {});
 const r = await eye.run({cmd, args: list.filter(v => v !== '' && v != null)});
 const content = [{type: 'text', text: JSON.stringify(r)}];
 if (cmd === 'shot' && r?.ok) content.push({type: 'image', mimeType: 'image/png', data: readFileSync(r.path).toString('base64')});
 return {content, isError: !r?.ok};
}

let queue = Promise.resolve();   // commands run one at a time, in order
let buf = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', chunk => {
 buf += chunk; let i;
 while ((i = buf.indexOf('\n')) >= 0) {
  const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
  if (!line) continue;
  let msg; try {msg = JSON.parse(line)} catch {fail(null, -32700, 'parse error'); continue}
  queue = queue.then(() => handle(msg)).catch(e => msg.id != null && fail(msg.id, -32603, String(e.message || e)));
 }
});
process.stdin.on('end', () => queue.then(() => eye.quit()).then(() => process.exit(0)));

async function handle(m) {
 const {id, method, params} = m;
 if (id == null) return;   // notifications (initialized, cancelled) need no answer
 switch (method) {
  case 'initialize': return reply(id, {protocolVersion: params?.protocolVersion || '2024-11-05', capabilities: {tools: {}}, serverInfo: {name: 'caelmor-eye', version: '0.1.0'}});
  case 'ping': return reply(id, {});
  case 'tools/list': return reply(id, {tools: TOOLS.map(([name, description, inputSchema]) => ({name, description, inputSchema}))});
  case 'tools/call': try {return reply(id, await call(params?.name, params?.arguments))} catch (e) {return fail(id, e.code || -32603, String(e.message || e))}
  default: return fail(id, -32601, 'method not found: ' + method);
 }
}
