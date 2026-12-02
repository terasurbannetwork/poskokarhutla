// Gerbang model sub-agent (15 Okt 2026, pola gemah-ripah 28 Sep 2026).
//
// Sub-agent tanpa model tertulis IKUT model sesi induk. Sesi induk di repo ini
// model perencana (Fable atau Opus), jadi tiap tugas latar `general-purpose`
// diam-diam membakar model mahal. Daftar putih, bukan daftar hitam: menolak
// "opus" saja meloloskan "fable" (1 Des 2026).
// Dua pagar:
//   1. env CLAUDE_CODE_SUBAGENT_MODEL di .claude/settings.json menurunkan
//      agent bawaan (tanpa frontmatter) ke Sonnet;
//   2. tiap agent khusus di .claude/agents/ wajib menulis `model:` sendiri
//      (pengerja sonnet, pemeriksa pola haiku).

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readdirSync, readFileSync } from 'node:fs'

const MURAH = ['sonnet', 'haiku']

test('settings repo menurunkan sub-agent bawaan ke model murah', () => {
  const s = JSON.parse(readFileSync('.claude/settings.json', 'utf8'))
  const m = s.env?.CLAUDE_CODE_SUBAGENT_MODEL ?? ''
  assert.notEqual(m, '', 'env.CLAUDE_CODE_SUBAGENT_MODEL hilang dari .claude/settings.json')
  assert.ok(MURAH.includes(m), `CLAUDE_CODE_SUBAGENT_MODEL=${m}: harus alias ${MURAH.join(' atau ')}`)
})

test('tiap agent khusus menulis model murah di frontmatter', () => {
  const dir = '.claude/agents'
  const berkas = readdirSync(dir).filter((f) => f.endsWith('.md'))
  assert.ok(berkas.length > 0, 'tidak ada agent di .claude/agents: gerbang ini tidak boleh lulus kosong')
  const salah = berkas.filter((f) => {
    const m = /^---[\s\S]*?\nmodel:\s*(\S+)[\s\S]*?\n---/.exec(readFileSync(`${dir}/${f}`, 'utf8'))
    return !m || !MURAH.includes(m[1])
  })
  assert.deepEqual(salah, [], `agent tanpa model: atau bermodel di luar ${MURAH.join('/')} (perencana hanya sesi induk)`)
})
