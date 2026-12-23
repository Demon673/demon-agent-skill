import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import test from 'node:test'

test('validate the plugin catalog as arrays with unique names and paths', t => {
  const dir = mkdtempSync(join(tmpdir(), 'skill-catalog-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  const root = join(dir, '.claude-plugin')
  mkdirSync(root)
  const group = { name: 'test', source: './skills/test', skills: ['./example'] }
  const env = Object.fromEntries(Object.entries(process.env).filter(([key]) => !/^git_|key|secret|token|password/i.test(key)))
  const run = (plugins, skills = [group.source], extra = '', expectedError) => {
    writeFileSync(join(root, 'marketplace.json'), JSON.stringify({ plugins }))
    writeFileSync(join(root, 'plugin.json'), JSON.stringify({ skills }))
    const result = spawnSync('pwsh', ['-NoProfile', '-Command', `
      $ErrorActionPreference = 'Stop'
      $ast = [scriptblock]::Create((Get-Content scripts/validate-skills.ps1 -Raw)).Ast
      $ast.FindAll({param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst]}, $false) |
        ForEach-Object { . ([scriptblock]::Create($_.Extent.Text)) }
      $dirs = @((Join-Path $env:FIXTURE 'skills/test/example'))
      if ($env:EXTRA) { $dirs += Join-Path $env:FIXTURE $env:EXTRA }
      Test-UniqueInstallNames $env:FIXTURE $dirs
      Test-PluginManifest $env:FIXTURE $dirs
    `], { env: {...env, FIXTURE: dir, EXTRA: extra}, encoding: 'utf8' })
    assert.ifError(result.error)
    if (expectedError) assert.match(result.stderr, expectedError)
    return result.status
  }
  assert.equal(run([group]), 0)
  assert.notEqual(run([group], [group.source], 'skills/test/unlisted', /missing: .*unlisted/), 0)
  assert.notEqual(run([group], [group.source], 'skills/other/example', /Duplicate skill install names/), 0)
  for (const invalid of [{name: ' '}, {name: {}}, {skills: './example'}, {skills: ['./example', './example']}]) {
    assert.notEqual(run([{ ...group, ...invalid }]), 0, JSON.stringify(invalid))
  }
  assert.notEqual(run(group), 0)
  assert.notEqual(run([group], group.source), 0)
})
