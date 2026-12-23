import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { copyFileSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import test from 'node:test'

const gates = {
  repository: new URL('./verify-doc-budgets.mjs', import.meta.url),
  scaffold: new URL('../skills/agent/setup-demon-skills/scripts/verify-doc-budgets.mjs', import.meta.url),
}

function fixture(t, gate, docs) {
  const root = mkdtempSync(join(tmpdir(), 'doc-budgets-'))
  t.after(() => rmSync(root, { recursive: true, force: true }))
  mkdirSync(join(root, 'scripts'))
  const cli = join(root, 'scripts', 'verify-doc-budgets.mjs')
  copyFileSync(gate, cli)
  const manifest = {}
  for (const [path, text, ceiling] of docs) {
    if (text !== null) writeFileSync(join(root, path), text)
    manifest[path] = ceiling
  }
  writeFileSync(join(root, 'scripts', 'doc-budgets.manifest.json'), JSON.stringify(manifest))
  const env = Object.fromEntries(Object.entries(process.env).filter(([key]) => !/^git_|key|secret|token|password/i.test(key)))
  return (...args) => spawnSync(process.execPath, [cli, ...args], { cwd: root, env, encoding: 'utf8' })
}

for (const [name, gate] of Object.entries(gates)) {
  test(`${name} admits exact multilingual ceilings and lists the same totals`, t => {
    const run = fixture(t, gate, [
      ['han.md', '中文预算测试甲', 7],
      ['hiragana.md', 'あいうえおかき', 7],
      ['katakana.md', 'アイウエオカキ', 7],
      ['hangul.md', '가나다라마바사', 7],
      ['mixed.md', 'API中文 v2', 4],
      ['english.md', 'hello world', 2],
      ['empty.md', ' \t\r\n ', 1],
    ])
    const listed = run('--list')
    assert.equal(listed.status, 0, listed.stderr)
    assert.deepEqual(listed.stdout.trim().split('\n').map(row => row.replace(/\s+/g, ' ')), [
      'ok 7 / 7 han.md', 'ok 7 / 7 hiragana.md', 'ok 7 / 7 katakana.md', 'ok 7 / 7 hangul.md',
      'ok 4 / 4 mixed.md', 'ok 2 / 2 english.md', 'ok 0 / 1 empty.md',
    ])
    const result = run()
    assert.equal(result.status, 0, result.stderr)
  })

  test(`${name} fails one unit over the ceiling and lists the same overage`, t => {
    const run = fixture(t, gate, [
      ['mixed.md', 'API中文 v2', 3],
      ['english.md', 'hello world', 1],
      ['han.md', '中文预算测试甲', 6],
    ])
    const result = run()
    assert.equal(result.status, 1)
    assert.match(result.stderr, /mixed\.md: 4 budget units.*3/)
    assert.match(result.stderr, /english\.md: 2 budget units.*1/)
    assert.match(result.stderr, /han\.md: 7 budget units.*6/)
    const listed = run('--list')
    assert.equal(listed.status, 0)
    assert.match(listed.stdout, /OVER\s+4 \/ 3\s+mixed\.md/)
    assert.match(listed.stdout, /OVER\s+2 \/ 1\s+english\.md/)
    assert.match(listed.stdout, /OVER\s+7 \/ 6\s+han\.md/)
  })

  test(`${name} counts mixed punctuation, supplementary Han and decomposed letters consistently`, t => {
    const run = fixture(t, gate, [
      ['punctuation.md', '“你，好！”API。中文，v2!', 6],
      ['english.md', 'foo,bar -- hello-world!', 3],
      ['han.md', 'A𠀀中B', 4],
      ['kana.md', 'か\u3099キ\u3099ー', 3],
      ['jamo.md', '\u1100\u1161\u11A8한', 2],
      ['marks.md', '文\u0301字\uFE00cafe\u0301', 3],
    ])
    const listed = run('--list')
    assert.equal(listed.status, 0)
    assert.deepEqual(listed.stdout.trim().split('\n').map(row => row.replace(/\s+/g, ' ')), [
      'ok 6 / 6 punctuation.md', 'ok 3 / 3 english.md', 'ok 4 / 4 han.md',
      'ok 3 / 3 kana.md', 'ok 2 / 2 jamo.md', 'ok 3 / 3 marks.md',
    ])
    const result = run()
    assert.equal(result.status, 0, result.stderr)
  })

  test(`${name} retains missing-file and positive-integer checks`, t => {
    const run = fixture(t, gate, [
      ['missing.md', null, 1],
      ['zero.md', '', 0],
      ['negative.md', '', -1],
      ['fraction.md', '', 1.5],
      ['string.md', '', '7'],
    ])
    const result = run()
    assert.equal(result.status, 1)
    assert.match(result.stderr, /missing\.md: budgeted file does not exist/)
    assert.equal(result.stderr.match(/ceiling must be a positive integer/g)?.length, 4)
    const listed = run('--list')
    assert.equal(listed.status, 0)
    assert.match(listed.stdout, /^MISS .*missing\.md/m)
    assert.equal(listed.stdout.match(/^BAD /gm)?.length, 4)
  })
}
