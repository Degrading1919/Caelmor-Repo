import {build} from 'esbuild';
import fs from 'node:fs';
const bin=fs.readFileSync('bend.bin').toString('base64');
const js=await build({entryPoints:['world.js'],bundle:true,format:'esm',target:'es2022',minify:true,write:false,legalComments:'inline',
 plugins:[{name:'embed-ground',setup(api){
 api.onLoad({filter:/land\.js$/},()=>({contents:fs.readFileSync('land.js','utf8').replace("await(await fetch('./bend.bin')).arrayBuffer()","Uint8Array.from(atob('"+bin+"'),s=>s.charCodeAt(0)).buffer"),loader:'js'}))
 }}]});
const html=fs.readFileSync('index.html','utf8').replace(/<script type=importmap>.*?<\/script>/,'')
 .replace('<script type=module src="./world.js"></script>',()=>'<!-- Includes Three.js\n'+fs.readFileSync('node_modules/three/LICENSE','utf8')+'-->\n<script type="module">\n'+js.outputFiles[0].text+'\n</script>');
// Keep the emitted shader strings free of trailing blanks and mixed indentation.
fs.writeFileSync('Whisperflow.html',html.replace(/[ \t]+$/gm,'').replace(/^[ \t]+/gm,''));
