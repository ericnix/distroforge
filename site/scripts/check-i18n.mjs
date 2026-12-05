#!/usr/bin/env node
/**
 * Verifica a consistência do i18n do site.
 *
 * Pega dois erros que passariam desapercebidos e só apareceriam na página:
 *   1. `t(lang, 'chave.que.nao.existe')` — o fallback devolveria a chave
 *      crua e ela apareceria para o usuário;
 *   2. chave definida em `en` e nunca usada — quase sempre é renomeio
 *      esquecido no componente, e aí o texto some do idioma principal.
 *
 * Os dicionários são lidos por parsing (e não importados) porque o Node não
 * resolve `import './en/hero'` sem a extensão `.ts`, e o Astro/Vite sim —
 * os dois mundos convivem e este script fica do lado que não tem build.
 *
 * Uso: npm run check:i18n
 */
import { readdir, readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SRC = path.join(ROOT, 'src');

/** `'chave.nome':` no início de uma linha (com indentação). */
const KEY_DEF = /^\s*'([a-z][\w.]*)':/gm;
/** `t(lang, 'chave')` e `tf(lang, 'chave', …)`, aspas simples ou duplas. */
const KEY_USE = /\b[ft]f?\(\s*lang\s*,\s*['"]([^'"]+)['"]/g;

async function* walk(dir) {
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) yield* walk(full);
    else if (/\.(astro|svelte)$/.test(entry.name)) yield full;
  }
}

// ── definidas: tudo em src/i18n/en/**.ts
const defined = new Map(); // chave -> arquivo
const enDir = path.join(SRC, 'i18n', 'en');
for (const entry of await readdir(enDir, { withFileTypes: true })) {
  if (!entry.isFile() || !entry.name.endsWith('.ts')) continue;
  const source = await readFile(path.join(enDir, entry.name), 'utf8');
  for (const match of source.matchAll(KEY_DEF)) defined.set(match[1], entry.name);
}

// ── usadas: nos componentes e páginas (os dicionários ficam de fora)
const used = new Map(); // chave -> [arquivo]
const sources = new Map(); // arquivo -> conteúdo, reaproveitado no de órfãs
for await (const file of walk(SRC)) {
  const source = await readFile(file, 'utf8');
  sources.set(file, source);
  for (const match of source.matchAll(KEY_USE)) {
    const key = match[1];
    if (!used.has(key)) used.set(key, []);
    used.get(key).push(path.relative(ROOT, file));
  }
}

/**
 * Para as órfãs vale qualquer menção como literal, não só a chamada: vários
 * componentes guardam a chave num objeto (`label: 'mock.screen.welcome'`) e
 * resolvem depois com `t(lang, item.label)`. Filtrar só por `t(` marcaria
 * como órfã tudo que é dado estruturado.
 */
const everything = [...sources.values()].join('\n');
const referenced = (key) => everything.includes(`'${key}'`) || everything.includes(`"${key}"`);

const missing = [...used.keys()].filter((key) => !defined.has(key)).sort();
const orphans = [...defined.keys()].filter((key) => !referenced(key)).sort();

let failed = false;

if (missing.length) {
  failed = true;
  console.error(`✗ ${missing.length} chave(s) usada(s) e não definida(s) em en/ — a página mostraria a chave crua:`);
  for (const key of missing) {
    console.error(`    ${key}   (${[...new Set(used.get(key))].join(', ')})`);
  }
}

if (orphans.length) {
  console.warn(`! ${orphans.length} chave(s) definida(s) e não usada(s) — provável renomeio esquecido:`);
  for (const key of orphans) console.warn(`    ${key}`);
}

// ── cobertura dos outros idiomas
// Não é erro (o fallback cobre), mas é o indicador de quanto falta até a
// página estar de verdade no idioma em vez de meio em inglês.
const fallbacks = ['es', 'pt', 'zh'];
console.log('');
for (const lang of fallbacks) {
  const dir = path.join(SRC, 'i18n', lang);
  let count = 0;
  try {
    for (const entry of await readdir(dir, { withFileTypes: true })) {
      if (!entry.isFile() || !entry.name.endsWith('.ts')) continue;
      const source = await readFile(path.join(dir, entry.name), 'utf8');
      for (const match of source.matchAll(KEY_DEF)) count++;
    }
  } catch {
    // diretório ainda não criado — o idioma está inteiro em inglês
  }
  const pct = defined.size ? Math.round((count / defined.size) * 100) : 0;
  const bar = '█'.repeat(Math.round(pct / 5)).padEnd(20, '░');
  const done = count >= defined.size;
  console.log(`  ${lang}  ${bar} ${count}/${defined.size} (${pct}%)${done ? ' ✓' : ''}`);
}

if (failed) process.exit(1);
console.log(`\n✓ i18n ok: ${used.size} chaves usadas, ${defined.size} definidas em en/`);
