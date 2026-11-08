import { createHash } from 'node:crypto';
import { readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join, relative, resolve } from 'node:path';

function filesUnder(root, dir = root) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return filesUnder(root, path);
    if (!entry.isFile() || entry.name === 'SHA256SUMS.txt') return [];
    return [path];
  });
}

for (const arg of process.argv.slice(2)) {
  const root = resolve(arg);
  if (!statSync(root).isDirectory()) throw new Error(`${root} is not a directory`);
  const lines = filesUnder(root)
    .sort()
    .map((path) => {
      const digest = createHash('sha256').update(readFileSync(path)).digest('hex');
      return `${digest}  ${relative(root, path).replaceAll('\\', '/')}`;
    });
  writeFileSync(join(root, 'SHA256SUMS.txt'), `${lines.join('\n')}\n`, 'utf8');
}
