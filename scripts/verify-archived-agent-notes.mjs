#!/usr/bin/env node
// Verify and append-seal the frozen Agent Note archive. Faithful port of
// deepseek-harness scripts/verify-archived-agent-notes.ts (minus the git
// baseline merge check, which is dsh-specific).

import { createHash } from 'node:crypto'
import { existsSync, readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { gitBlobHash } from './lib/git.mjs'
import { parseTranslationPairingRecord, translationPairPaths } from './lib/record.mjs'
import { pairAnchorOfArgument } from './lib/scope.mjs'

const root = resolve(fileURLToPath(new URL('..', import.meta.url)))
const archiveRoot = join(root, '.agents/notes/archived')
const manifestPath = join(archiveRoot, 'manifest.json')
const CLASSES = ['feature', 'bug-fix', 'simplification', 'architecture', 'process', 'testing']
const ALLOWED_ROOT_FILES = new Set(['AGENTS.md', 'manifest.json'])

function archiveContentHash(content) {
  return `sha256:${createHash('sha256').update(content).digest('hex')}`
}

function parseManifest(text) {
  const value = JSON.parse(text)
  if (Object.keys(value).sort().join(',') !== 'files,version') throw new Error('expected exactly the fields `version` and `files`')
  if (value.version !== 1) throw new Error('unsupported manifest version (expected 1)')
  if (typeof value.files !== 'object' || value.files === null || Array.isArray(value.files)) throw new Error('`files` must be an object')
  const files = {}
  for (const [path, hash] of Object.entries(value.files)) {
    if (typeof hash !== 'string' || !/^sha256:[0-9a-f]{64}$/.test(hash)) throw new Error(`invalid content hash for ${path}`)
    files[path] = hash
  }
  return { version: 1, files }
}

function renderManifest(files) {
  return JSON.stringify({ version: 1, files: Object.fromEntries(Object.entries(files).sort()) }, null, 2) + '\n'
}

function archiveDate(path, content) {
  const date = /^Status: implemented(?:\r?\n)+Archived: (\d{4}-\d{2}-\d{2})$/m.exec(content.toString('utf8'))?.[1]
  if (!date || !Number.isFinite(Date.parse(date)) || !new Date(date).toISOString().startsWith(date)) {
    errors.push(`${path}: expected Status: implemented immediately followed by a valid Archived: YYYY-MM-DD`)
  }
  return date
}

const args = process.argv.slice(2)
const writeMode = args.length === 1 && args[0] === '--write'
if (args.length > 0 && !writeMode) {
  console.error('verify-archived-agent-notes: usage: node scripts/verify-archived-agent-notes.mjs [--write]')
  process.exit(1)
}

const errors = []

let manifest = { version: 1, files: {} }
if (existsSync(manifestPath)) {
  try {
    manifest = parseManifest(readFileSync(manifestPath, 'utf8'))
  } catch (error) {
    errors.push(`archived/manifest.json: ${error instanceof Error ? error.message : String(error)}`)
  }
} else if (!writeMode) {
  errors.push('archived/manifest.json is required; seal new artifacts with `node scripts/verify-archived-agent-notes.mjs --write`')
}

if (!existsSync(join(archiveRoot, 'AGENTS.md'))) errors.push('archived/AGENTS.md is required')

const artifacts = new Map()
const nextFiles = { ...manifest.files }
const added = []

for (const entry of readdirSync(archiveRoot, { withFileTypes: true })) {
  if (entry.isFile()) {
    if (!ALLOWED_ROOT_FILES.has(entry.name)) errors.push(`archived/${entry.name}: unexpected root file`)
    continue
  }
  if (!entry.isDirectory()) {
    errors.push(`archived/${entry.name}: only regular files and kind directories are allowed`)
    continue
  }
  if (!CLASSES.includes(entry.name)) {
    errors.push(`archived/${entry.name}: unknown class folder`)
    continue
  }
  const folder = `.agents/notes/archived/${entry.name}`
  const files = new Set()
  const anchors = new Set()
  for (const file of readdirSync(join(root, folder), { withFileTypes: true })) {
    if (file.isFile() && file.name === '.gitkeep') continue
    const path = `${folder}/${file.name}`
    if (!file.isFile() || !(file.name.endsWith('.md') || file.name.endsWith('.i18n.yaml'))) {
      errors.push(`${path}: expected a regular archived note or consistency record`)
      continue
    }
    files.add(path)
    anchors.add(pairAnchorOfArgument(path))
  }
  for (const source of anchors) {
    const paths = translationPairPaths(source)
    const missing = Object.values(paths).filter((path) => !files.has(path))
    if (missing.length) {
      errors.push(`${source}: archived triplet must be complete (missing ${missing.join(', ')})`)
      continue
    }
    const en = readFileSync(join(root, source))
    const zh = readFileSync(join(root, paths.zh))
    const record = parseTranslationPairingRecord(readFileSync(join(root, paths.meta), 'utf8'), paths)
    if (!record) {
      errors.push(`${paths.meta}: malformed consistency record`)
    } else if (record.sourceHash !== gitBlobHash(en) || record.zhHash !== gitBlobHash(zh)) {
      errors.push(`${paths.meta}: consistency record must contain the current Git blob hashes of both archived sides`)
    }
    if (archiveDate(source, en) !== archiveDate(paths.zh, zh)) {
      errors.push(`${source}: both sides must carry the same archive date`)
    }
    if ((manifest.files[source] === undefined) !== (manifest.files[paths.zh] === undefined)) {
      errors.push(`${source}: partially sealed pair, recover the missing seal from a trusted baseline`)
    }
    for (const [path, content] of [[source, en], [paths.zh, zh]]) {
      const hash = archiveContentHash(content)
      artifacts.set(path, hash)
      if (manifest.files[path] === undefined) {
        if (!writeMode) errors.push(`${path}: unsealed artifact, run the archive gate with --write`)
        nextFiles[path] = hash
        added.push(path)
      }
    }
  }
}

// Preserve every sealed path/hash and reject changed content.
for (const [path, expected] of Object.entries(manifest.files)) {
  const hash = artifacts.get(path)
  if (hash === undefined) {
    errors.push(`${path}: sealed artifact missing from archive`)
  } else if (hash !== expected) {
    errors.push(`${path}: sealed content hash changed`)
  }
}

if (writeMode) {
  if (errors.length > 0) {
    console.error('verify-archived-agent-notes: cannot seal, archive is invalid:')
    for (const e of errors) console.error(`  ${e}`)
    process.exit(1)
  }
  writeFileSync(manifestPath, renderManifest(nextFiles))
  console.log(`verify-archived-agent-notes: sealed ${added.length} artifact(s); ${Object.keys(nextFiles).length} total in manifest.`)
  process.exit(0)
}

if (errors.length === 0) {
  console.log(`verify-archived-agent-notes: ${artifacts.size / 2} archived triplet(s) checked, all sealed.`)
  process.exit(0)
}

console.error('verify-archived-agent-notes: violations found:')
for (const e of errors) console.error(`  ${e}`)
process.exit(1)
