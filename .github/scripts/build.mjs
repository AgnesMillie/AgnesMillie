#!/usr/bin/env node
// Gera todas as imagens do README.
//
//   GH_TOKEN=... node .github/scripts/build.mjs <perfil>
//   node .github/scripts/build.mjs <perfil> --fixture dados.json   (sem rede)
//
// assets/   peças fixas: títulos, botões, capas dos projetos, símbolos
// profile/  peças de dados: capa e números do ano vigente

import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { button, covers, heading, symbols } from './lib/art.mjs';
import { hero, languages, monthly, rhythm, totals } from './lib/charts.mjs';
import { fetchProfile } from './lib/github.mjs';
import { currentYear, summarize } from './lib/metrics.mjs';
import { THEMES } from './lib/theme.mjs';

const IDENTITY = { name: ['Agnes', 'Millie'], role: 'Engenharia de Software Sênior' };

/** Uma versão da peça para cada tema do GitHub. */
const themed = (name, draw) => Object.entries(THEMES).map(([id, theme]) => [`${name}-${id}.svg`, draw(theme)]);

async function save(folder, files) {
  await mkdir(folder, { recursive: true });
  await Promise.all(files.map(([name, content]) => writeFile(`${folder}/${name}`, content)));
  console.log(`[ok] ${folder}: ${files.length} arquivos`);
}

const [login, flag, fixture] = process.argv.slice(2);
if (!login || (flag && (flag !== '--fixture' || !fixture))) {
  console.error('uso: build.mjs <perfil> [--fixture dados.json]');
  process.exit(1);
}

const period = currentYear();
const profile = fixture ? JSON.parse(await readFile(fixture, 'utf8')) : await fetchProfile(login, period, process.env.GH_TOKEN);
const data = summarize(profile, period, login);

await save('assets', [
  ...themed('titulo-ano', (theme) => heading('O ano em curso', theme)),
  ...themed('titulo-projetos', (theme) => heading('Projetos', theme)),
  ...themed('titulo-areas', (theme) => heading('Áreas de atuação', theme)),
  ...themed('botao-repositorios', (theme) => button('Ver repositórios', theme)),
  ['botao-portfolio.svg', button('Ver portfólio', THEMES.light, { filled: true })],
  ...covers(),
  ...symbols(),
]);
await save('profile', [
  ['capa.svg', hero(data, IDENTITY)],
  ...themed('total', (theme) => totals(data, theme)),
  ...themed('meses', (theme) => monthly(data, theme)),
  ...themed('ritmo', (theme) => rhythm(data, theme)),
  ...themed('linguagens', (theme) => languages(data, theme)),
]);
console.log(`[ok] ${data.year}: ${data.total} contribuições até ${data.today}`);
