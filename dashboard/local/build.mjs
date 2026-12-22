import { build } from 'vite';
import vue from '@vitejs/plugin-vue';
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('.', import.meta.url));
const outDir = root + '../dist-local';
await build({
  root,
  configFile: false,
  publicDir: '../public',
  plugins: [vue()],
  build: { outDir, emptyOutDir: true },
});
const files = {};
for (const rel of readdirSync(outDir, { recursive: true, withFileTypes: false })) {
  if (rel === 'assets') continue;
  const data = readFileSync(outDir + '/' + rel);
  if (rel.endsWith('.js') && /D04|演示场景|全部可用|模拟量化|示例回复/.test(data.toString()))
    throw Error('demo code');
  files[rel.replaceAll('\\', '/')] = createHash('sha256').update(data).digest('hex');
}
writeFileSync(root + '../../config/web.json', JSON.stringify({ build: 'ML01-1.0.2', integration: 'ML02-D2.1', files }, null, 2));
