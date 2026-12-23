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
  const run = (plugins, skills = [group.source]) => {
    writeFileSync(join(root, 'marketplace.json'), JSON.stringify({ plugins }))
    writeFileSync(join(root, 'plugin.json'), JSON.stringify({ skills }))
    const result = spawnSync('pwsh', ['-NoProfile', '-Command', `
      $ErrorActionPreference = 'Stop'
      $ast = [scriptblock]::Create((Get-Content scripts/validate-skills.ps1 -Raw)).Ast
      $ast.FindAll({param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst]}, $false) |
        ForEach-Object { . ([scriptblock]::Create($_.Extent.Text)) }
      Test-PluginManifest $env:FIXTURE @((Join-Path $env:FIXTURE 'skills/test/example'))
    `], { env: {...process.env, FIXTURE: dir}, encoding: 'utf8' })
    assert.ifError(result.error)
    return result.status
  }
  assert.equal(run([group]), 0)
  for (const invalid of [{name: ' '}, {name: {}}, {skills: './example'}, {skills: ['./example', './example']}]) {
    assert.notEqual(run([{ ...group, ...invalid }]), 0, JSON.stringify(invalid))
  }
  assert.notEqual(run(group), 0)
  assert.notEqual(run([group], group.source), 0)
})
