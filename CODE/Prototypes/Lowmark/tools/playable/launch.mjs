// Open the printed local URL in a browser. Keep the authority running in a
// separate terminal. Without an index this is the stock loose-file control.
import {gateway} from './gateway.mjs';

const args = process.argv.slice(2);
const option = (k, d) => {const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d};
const g = await gateway({hostPort: Number(option('--host', process.env.LOWMARK_PORT || 4218)), port: Number(option('--port', 47502)),
 indexPath: option('--index'), nativeUrl: option('--native'), wire: option('--wire', 'plain'), verify: args.includes('--verify')});
console.log(g.url);
process.once('SIGINT', async () => {await g.close(); process.exit(0)});
