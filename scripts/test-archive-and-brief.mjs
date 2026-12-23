import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'
import { gitBlobHash, runGit } from './lib/git.mjs'
import { renderTranslationPairingRecord, translationPairPaths } from './lib/record.mjs'

const repo = fileURLToPath(new URL('..', import.meta.url))
const archive = '.agents/notes/archived'
const note = archive + '/process/2026-01-01-test.md'
const body = 'Status: implemented\n\nArchived: 2026-03-15\n'

function fixture(t, script) {
  const root = mkdtempSync(join(tmpdir(), 'pair-checks-'))
  t.after(() => rmSync(root, { recursive: true, force: true }))
  for (const file of ['lib', script, 'translation-pairing.manifest.json']) {
    cpSync(join(repo, 'scripts', file), join(root, 'scripts', file), { recursive: true })
  }
  function write(file, text) {
    mkdirSync(dirname(join(root, file)), { recursive: true })
    writeFileSync(join(root, file), text)
  }
  function pair(anchor, en, zh) {
    const paths = translationPairPaths(anchor)
    write(anchor, en)
    write(paths.zh, zh)
    write(paths.meta, renderTranslationPairingRecord(paths, {
      sourceHash: gitBlobHash(Buffer.from(en)), zhHash: gitBlobHash(Buffer.from(zh)),
    }))
  }
  function run(status, ...args) {
    const result = spawnSync(process.execPath, ['scripts/' + script, ...args], { cwd: root, encoding: 'utf8' })
    assert.equal(result.status, status, result.error?.message || result.stderr || result.stdout)
    return result.stdout + result.stderr
  }
  return { root, read: (path) => readFileSync(join(root, path), 'utf8'), write, pair, run }
}

test('archive checks every seal, appends only new pairs, and refuses rewritten content', (t) => {
  const { write, read, pair, run } = fixture(t, 'verify-archived-agent-notes.mjs')
  const manifest = archive + '/manifest.json'
  write(archive + '/AGENTS.md', '')
  write(archive + '/process/.gitkeep', '')
  write(manifest, '{"version":1,"files":{}}')
  pair(note, body + 'English', body + '中文')
  assert.match(run(1), /unsealed artifact/)
  run(0, '--write')
  const sealed = read(manifest)
  const { files } = JSON.parse(sealed)
  assert.equal(Object.keys(files).length, 2)
  for (const [path, hash] of Object.entries(files)) {
    write(manifest, JSON.stringify({ version: 1, files: { [path]: hash } }))
    assert.match(run(1), /unsealed artifact/)
    const partial = read(manifest)
    assert.match(run(1, '--write'), /partially sealed pair/)
    assert.equal(read(manifest), partial)
    write(manifest, sealed)
  }
  run(0)
  pair(note, body + 'English', body + '改写')
  assert.match(run(1, '--write'), /sealed content hash changed/)
  assert.equal(read(manifest), sealed)
})

test('archive rejects orphan files, invalid status, and differing dates before sealing', (t) => {
  const { write, pair, run } = fixture(t, 'verify-archived-agent-notes.mjs')
  write(archive + '/AGENTS.md', '')
  const { zh, meta } = translationPairPaths(note)
  write(meta, '')
  assert.match(run(1, '--write'), /archived triplet must be complete/)
  write(note, body)
  assert.match(run(1, '--write'), /missing .*test\.zh\.md/)
  write(zh, body)
  assert.match(run(1, '--write'), /malformed consistency record/)
  pair(note, body, body.replace('implemented', 'proposed'))
  assert.match(run(1, '--write'), /Status: implemented/)
  pair(note, body, body.replace('03-15', '02-30'))
  assert.match(run(1, '--write'), /valid Archived/)
  pair(note, body, body.replace('03-15', '03-16'))
  assert.match(run(1, '--write'), /same archive date/)
  write(note, body + 'edited')
  assert.match(run(1, '--write'), /Git blob hashes/)
  write(archive + '/process/orphan.zh.md', body)
  assert.match(run(1, '--write'), /missing .*orphan\.md/)
})

test('brief reads history only for drifted sides and applies only validated code-only edits', (t) => {
  const { root, read, write, pair, run } = fixture(t, 'gen-translation-brief.mjs')
  symlinkSync(join(repo, 'node_modules'), join(root, 'node_modules'), process.platform === 'win32' ? 'junction' : 'dir')
  runGit(root, ['init', '--quiet'], 'initialize fixture')
  write('docs/i18n/terminology.md', '# Terms\n')
  const source = 'GLOSSARY.md'
  const other = translationPairPaths('README.md')
  const { zh, meta } = translationPairPaths(source)
  const en = '# English\n\n~~~js\nvalue = 1\n~~~\n'
  const cn = '# 中文\n\n~~~js\nvalue = 1\n~~~\n'
  pair(source, en, cn)
  const originalRecord = read(meta)
  // A clean pair must work even when neither historical blob is available.
  assert.match(run(0), /nothing to brief/)
  assert.match(run(2, source), /consistent with its record/)
  write(source, en.replace('1', '2'))
  assert.match(run(1, '--apply'), /git cat-file/)
  assert.equal(read(zh), cn)
  runGit(root, ['hash-object', '-w', '--stdin'], 'save English history only', en)
  assert.match(run(0, meta), /Mechanical update/)
  assert.equal(read(zh), cn)
  assert.match(run(2, '--apply', source, other.source), /incomplete pair/)
  assert.equal(read(zh), cn)
  pair(other.source, en, '#' + cn)
  write(other.source, en.replace('1', '9'))
  assert.match(run(1, '--apply'), /violates the pair structure/)
  assert.equal(read(zh), cn)
  assert.equal(read(other.zh), '#' + cn)
  pair(other.source, en, cn)
  run(0, '--apply', source)
  assert.equal(read(zh), cn.replace('1', '2'))
  assert.equal(read(meta), originalRecord)
  runGit(root, ['hash-object', '-w', '--stdin'], 'save Chinese history', cn)
  write(zh, cn.replace('1', '3'))
  const both = run(0, '--apply')
  assert.equal(both.match(/BOTH sides changed/g)?.length, 2)
  assert.equal(read(source), en.replace('1', '2'))
  assert.equal(read(zh), cn.replace('1', '3'))
  write(source, en)
  assert.match(run(0, '--apply', zh), /Chinese side changed/)
  assert.equal(read(source), en.replace('1', '3'))
  write(meta, 'invalid')
  assert.match(run(2), /malformed consistency record/)
})
