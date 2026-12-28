import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtempSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import test from 'node:test';
import {fileURLToPath} from 'node:url';

const script = fileURLToPath(new URL('../scripts/lint_readme.mjs', import.meta.url));

test('catalog lint accepts upstream punctuation but rejects extra top-level headings', t => {
  const cwd = mkdtempSync(join(tmpdir(), 'awesome-ai-lint-'));
  t.after(() => rmSync(cwd, {recursive: true, force: true}));
  const write = (name, contents) => writeFileSync(join(cwd, name), contents);
  const lint = () => spawnSync(process.execPath, [script, 'preview.md'], {cwd, encoding: 'utf8'});

  write('CONTRIBUTING.md', '# Contributing\n');
  write('README.md', '# Awesome AI\n\n- [a/b](https://github.com/a/b) — Watch these lectures!!\n');
  write('preview.md', '# Awesome AI\n\n- [c/d](https://github.com/c/d) — Classify ‘cat’ or ‘dog’.\n');
  const valid = lint();
  assert.equal(valid.status, 0, valid.stdout + valid.stderr);

  write('preview.md', '# Awesome AI\n\n# Extra Heading\n');
  const invalid = lint();
  assert.equal(invalid.status, 1);
  assert.match(invalid.stdout, /no-multiple-toplevel-headings/);
});
