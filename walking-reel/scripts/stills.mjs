// Render several stills of one composition from a single bundle.
// Usage: node scripts/stills.mjs <compId> <outDir> '<props json>' <scale> <frame> [<frame> ...]
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'path';
const [id, outDir, props, scale, ...frames] = process.argv.slice(2);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const inputProps = JSON.parse(props);
const composition = await selectComposition({serveUrl, id, inputProps});
for (const f of frames) {
  await renderStill({serveUrl, composition, frame: Number(f), inputProps, output: `${outDir}/f${String(f).padStart(5, '0')}.png`, scale: Number(scale), imageFormat: 'png'});
  console.log('still', f);
}
