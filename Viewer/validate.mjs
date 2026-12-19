import fs from 'node:fs/promises';
import { validateBytes } from 'gltf-validator';

const data = new Uint8Array(
  await fs.readFile(process.argv[2] ?? '../.world/output/getafe-centro/scene.glb'),
);
const result = await validateBytes(data, { uri: 'scene.glb', maxIssues: 100 });
const { numErrors, numWarnings, numInfos, messages } = result.issues;
console.log(
  JSON.stringify(
    {
      validator: result.validatorVersion,
      numErrors,
      numWarnings,
      numInfos,
      triangles: result.info.totalTriangleCount,
      draws: result.info.drawCallCount,
      sample: messages.slice(0, 5),
    },
    null,
    2,
  ),
);
if (numErrors || numWarnings) process.exitCode = 1;
