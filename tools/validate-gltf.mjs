// Chạy glTF Validator của Khronos trên một tệp và in báo cáo JSON.
// Cách dùng: node tools/validate-gltf.mjs <tệp.glb>
import { readFile } from 'node:fs/promises';
import { validateBytes } from 'gltf-validator';

const report = await validateBytes(new Uint8Array(await readFile(process.argv[2])));
console.log(JSON.stringify(report));
process.exitCode = report.issues.numErrors > 0 ? 1 : 0;
