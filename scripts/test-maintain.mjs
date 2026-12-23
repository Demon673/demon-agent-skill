import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import test from 'node:test'
import { maintain, resume } from './maintain.mjs'

const vendor = 'skills/dota2/dota2-custom-game-dev/references/vendor/vscode-dota2-tools'
const mirror = 'skills/agent/show-me/SKILL.md'
const note = '.agents/notes/implemented/process/2026-01-01-review'
const hash = 'a'.repeat(40)
const pr = 'https://github.com/Demon673/demon-agent-skill/pull/1'
const upstream = '.agents/skills/example/SKILL.md'
const extra = '.agents/skills/example/new.md'
const target = 'skills/agent/example/SKILL.md'
const engine = (source, version) => ({ source, version, decision: 'skipped', evidence: 'No changes in APIs used by this skill' })

// Real local Git index and commits, with all network, model, installation and publication calls intercepted.
function fixture(t, options = {}) {
  const root = mkdtempSync(join(tmpdir(), 'maintain-test-'))
  t.after(() => rmSync(root, { recursive: true, force: true }))
  const dir = join(root, 'public')
  const write = (file, text) => {
    const path = join(dir, file)
    mkdirSync(dirname(path), { recursive: true })
    writeFileSync(path, text)
  }
  const git = (...args) => execFileSync('git', ['-c', 'user.name=Test', '-c', 'user.email=test@example.org',
    '-c', 'commit.gpgSign=false', '-c', 'core.hooksPath=disabled', ...args], { cwd: dir, encoding: 'utf8' }).trim()
  let base, previous, current, remoteHead
  let queries = 0
  const writes = []
  const gates = []
  function fake(cwd, command, args, input) {
    if (command === 'gh' && args[0] === 'api') return ++queries === options.pending || writes.includes('pr') ? pr : ''
    if (command === 'git' && args[0] === 'clone') {
      assert.equal(args.at(-1), dir)
      assert.equal(args.at(-2), 'https://github.com/Demon673/demon-agent-skill.git')
      write(mirror, 'mirror')
      write('skills/dota2/dota2-custom-game-dev/SKILL.md', 'dota fixture')
      write('skills/agent/ask-demon/SKILL.md', 'protected skill')
      write(target, 'retained')
      write(vendor + '/UPSTREAM.json', JSON.stringify({ commit: 'b'.repeat(40) }))
      git('init', '-q')
      write(upstream, 'old')
      git('add', '.')
      git('commit', '-qm', 'Upstream baseline')
      previous = git('rev-parse', 'HEAD')
      write(upstream, 'revised')
      write(extra, 'new')
      git('add', '.')
      git('commit', '-qm', 'Upstream revision')
      current = git('rev-parse', 'HEAD')
      write('docs/skills-map.md', 'deepseek-ai/deepseek-harness/tree/' + previous + '/')
      write('docs/skills-map.zh.md', 'deepseek-ai/deepseek-harness/tree/' + previous + '/')
      git('add', '.')
      git('commit', '-qm', 'Fixture')
      base = git('rev-parse', 'HEAD')
      return ''
    }
    assert.equal(cwd, command === 'gh' || remoteHead && args[0] === 'ls-remote' ? root : dir)
    if (command === 'git') {
      if (args[0] === 'ls-remote') {
        if (options.offline) throw Error('source unavailable')
        if (args[2].includes('deepseek-ai')) return options.same ? previous : current
        if (args[1] !== '--exit-code') {
          assert.equal(args[2], 'refs/heads/maintenance/public-skills-' + base)
          if (!options.prior) return ''
          const tree = options.prior === 'same' ? git('write-tree') : git('rev-parse', base + '^{tree}')
          remoteHead = git('commit-tree', tree, '-p', base, '-m', 'Previously validated')
          git('update-ref', args[2], remoteHead)
          return remoteHead
        }
        if (args[3].startsWith('refs/heads/maintenance/')) return options.moved ? hash : git('rev-parse', args[3])
        return args[2].includes('Demon673') ? base : hash
      }
      if (args[0] === 'fetch') {
        if (args[1] === '--depth=2') assert.equal(git('rev-parse', args.at(-1)), remoteHead)
        else assert.deepEqual(args.slice(-2), [previous, current])
        return ''
      }
      if (args[0] === 'push') {
        assert.deepEqual(args, ['push', 'https://github.com/Demon673/demon-agent-skill.git', 'HEAD:refs/heads/maintenance/public-skills-' + base])
        remoteHead = git('rev-parse', 'HEAD')
        git('update-ref', args[2].slice('HEAD:'.length), remoteHead)
        writes.push('push')
        return ''
      }
      assert.ok(['rev-parse', 'diff', 'ls-files', 'add', 'commit', 'write-tree', 'restore'].includes(args[0]))
      return git(...args)
    }
    if (command === 'pwsh') {
      if (args.includes('scripts/validate-skills.ps1')) gates.push('validate-skills')
      if (args.at(-1).endsWith('update_references.ps1')) {
        write(vendor + '/UPSTREAM.json', JSON.stringify({ commit: hash }))
        if (options.update) write(vendor + '/LICENSE', 'changed')
      }
      if (args.includes('scripts/sync-show-me.ps1') && options.update) write(mirror, 'new mirror')
      return ''
    }
    if (command === 'codex' && args.includes('exec')) {
      assert.ok(args.includes('workspace-write'))
      assert.ok(args.includes('--search'))
      assert.match(input, /DeepSeek Harness/)
      const files = options.same ? [] : [{ status: 'M', path: upstream }, { status: 'A', path: extra }]
      assert.ok(input.includes(JSON.stringify(files)))
      if (options.update) {
        write(note + '.md', 'review')
        write(note + '.zh.md', '审核')
      }
      if (options.port) {
        write('docs/skills-map.md', 'deepseek-ai/deepseek-harness/tree/' + current + '/')
        write('docs/skills-map.zh.md', 'deepseek-ai/deepseek-harness/tree/' + current + '/')
        if (options.port === 'applied') write(target, 'updated retained skill')
      }
      if (options.stray) write(options.stray, 'unexpected change')
      writeFileSync(args[args.indexOf('-o') + 1], JSON.stringify({
        status: options.status ?? (options.update ? 'changed' : 'unchanged'),
        summary: 'Review findings',
        ports: files.map(({ path }) => options.port && path === upstream
          ? { path, decision: 'applied', target, evidence: 'Adopted revised check' }
          : { path, decision: 'skipped', target: '', evidence: 'No retained equivalent' }),
        roblox: engine('https://create.roblox.com/docs/release-notes/123', '123'),
        unreal: engine('https://dev.epicgames.com/documentation/en-us/unreal-engine/5-6', '5.6'),
        dota: engine('https://www.dota2.com/patches/7.39', '7.39'),
        ...options.report,
      }))
      return ''
    }
    if (command === 'node') {
      assert.deepEqual(args, ['scripts/verify-translation-pairing.mjs', '--write', note + '.md', ...(options.port ? ['docs/skills-map.md'] : [])])
      write(note + '.i18n.yaml', 'reviewed')
      if (options.port) write('docs/skills-map.i18n.yaml', 'reviewed')
      return ''
    }
    if (command === 'codex' && args[0] === 'sandbox') {
      gates.push(args.at(-1))
      if (options.fail) throw Error('validation failed')
      return ''
    }
    if (command === 'gh' && args[1] === 'view') {
      assert.equal(args[2], pr)
      return JSON.stringify({ state: 'OPEN', headRefOid: remoteHead, baseRefName: 'main', url: pr })
    }
    assert.deepEqual([command, ...args.slice(0, 2)], ['gh', 'pr', 'create'])
    assert.match(input, /Review findings/)
    assert.match(input, /roblox 123 \(skipped\)/)
    if (!options.same) assert.ok(input.includes(upstream))
    assert.match(input, /https:\/\/github.com\/humanlayer\/skills\/tree\//)
    if (options.failCreate) throw Error('simulated create failure')
    writes.push('pr')
    return pr
  }
  return { run: () => maintain(root, Boolean(options.publish), fake), retry: () => resume(root, fake), writes, gates, dir }
}

test('manual maintenance skips an open PR before cloning and rechecks before pushing', t => {
  for (const pending of [1, 2]) {
    const f = fixture(t, { pending, update: true, publish: true })
    assert.equal(f.run(), 'Pending maintenance PR: ' + pr)
    assert.deepEqual(f.writes, [])
  }
})

test('metadata-only upstream change creates no PR and leaves the prior snapshot record', t => {
  const f = fixture(t, { publish: true })
  assert.match(f.run(), /No relevant updates/)
  assert.equal(JSON.parse(readFileSync(join(f.dir, vendor, 'UPSTREAM.json'), 'utf8')).commit, 'b'.repeat(40))
  assert.deepEqual(f.writes, [])
})

test('blocked sources, scope escapes, generated edits and failed gates stop before push', t => {
  for (const [options, error] of [
    [{ offline: true }, /source unavailable/],
    [{ status: 'blocked' }, /Review blocked/],
    [{ stray: '.github/workflows/gates.yml' }, /Outside maintenance scope/],
    [{ stray: 'skills/agent/ask-demon/SKILL.md' }, /Outside maintenance scope/],
    [{ stray: 'docs/skills-map.md' }, /Missing counterpart change/],
    [{ stray: note + '.i18n.yaml' }, /cannot edit a pairing record/],
    [{ stray: mirror }, /git/],
    [{ fail: true }, /validation failed/],
  ]) {
    const f = fixture(t, { update: true, publish: true, ...options })
    assert.throws(f.run, error)
    assert.deepEqual(f.writes, [])
  }
})

test('upstream review requires exact path coverage, primary evidence and application records', t => {
  const port = { path: upstream, decision: 'applied', target, evidence: 'Retain the relevant workflow' }
  for (const [report, error] of [
    [{ ports: [] }, /Unreviewed upstream paths/],
    [{ ports: [port, port] }, /invalid port/],
    [{ ports: [port, { ...port, path: extra }] }, /requires the new upstream baseline/],
    [{ roblox: engine('https://create.roblox.com/docs/', '123') }, /Missing primary evidence/],
    [{ unreal: engine('https://dev.epicgames.com/docs/release', 'latest') }, /Missing primary evidence/],
    [{ dota: { ...engine('https://www.dota2.com/patches/7.39', '7.39'), evidence: '' } }, /Missing primary evidence/],
  ]) {
    const f = fixture(t, { publish: true, update: true, report })
    assert.throws(f.run, error)
    assert.deepEqual(f.writes, [])
  }
  assert.match(fixture(t, { same: true }).run(), /No relevant updates/)
  assert.throws(fixture(t, { update: true, port: 'missing' }).run, /Missing retained skill change/)
  assert.match(fixture(t, { update: true, port: 'applied' }).run(), /Adopted revised check/)
})

test('resume a published branch after PR failure only if unchanged, without re-running the worker', t => {
  const options = { update: true, publish: true, failCreate: true }
  const f = fixture(t, options)
  assert.throws(f.run, /--pr --resume/)
  assert.deepEqual(f.writes, ['push'])
  options.failCreate = false
  options.moved = true
  assert.throws(f.retry, /branch or main moved/)
  options.moved = false
  assert.equal(f.retry(), pr)
  assert.equal(f.retry(), 'Pending maintenance PR: ' + pr)
  assert.deepEqual(f.writes, ['push', 'pr'])
  assert.equal(f.gates.length, 3)
})

test('re-use only a matching previously pushed tree, never overwrite a conflicting one', t => {
  const matching = fixture(t, { update: true, publish: true, prior: 'same' })
  assert.equal(matching.run(), pr)
  assert.deepEqual(matching.writes, ['pr'])
  const mismatch = fixture(t, { update: true, publish: true, prior: 'different' })
  assert.throws(mismatch.run, /Different remote branch/)
  assert.deepEqual(mismatch.writes, [])
})

test('rehearsal and explicit publication share validation, only --pr publishes', t => {
  for (const publish of [false, true]) {
    const f = fixture(t, { update: true, publish })
    assert.match(f.run(), publish ? /pull\/1$/ : /Rehearsal passed/)
    assert.deepEqual(f.gates, ['validate-skills', 'scripts/run-doc-gates.mjs', 'scripts/run-tests.mjs'])
    assert.deepEqual(f.writes, publish ? ['push', 'pr'] : [])
  }
})
