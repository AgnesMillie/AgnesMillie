#!/usr/bin/env node
// Gera todas as imagens do README.
//
//   GH_TOKEN=... node .github/scripts/build.mjs <perfil>
//   node .github/scripts/build.mjs <perfil> --fixture dados.json   (sem rede)
//
// assets/   peças fixas: títulos, botões, discos dos projetos, instrumentos, encerramento
// profile/  peças de dados: capa, forma de onda, mesa de som e recordes do ano vigente

import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { button, heading, instruments, outro, sleeves } from './lib/art.mjs';
import { hero, mixer, singles, waveform } from './lib/charts.mjs';
import { fetchProfile } from './lib/github.mjs';
import { currentYear, summarize } from './lib/metrics.mjs';

const IDENTITY = { name: ['Agnes', 'Millie'], role: ['Engenharia de', 'Software Sênior'] };

/** Ordem das faixas, a mesma das seções do README. */
const TRACKS = {
  A1: 'Quem está tocando',
  A2: 'As gravações',
  A3: 'O repertório',
  B1: 'Os instrumentos',
  B2: 'Rotação',
  B3: 'Faixas bônus',
};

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
  ...Object.entries(TRACKS).map(([track, label]) => [`faixa-${track.toLowerCase()}.svg`, heading(track, label)]),
  ['botao-portfolio.svg', button('Visitar o portfólio', { play: true })],
  ['botao-catalogo.svg', button('Ver o catálogo completo')],
  ...sleeves(),
  ...instruments(),
  ['encerramento.svg', outro()],
]);
await save('profile', [
  ['capa.svg', hero(data, IDENTITY)],
  ['rotacao.svg', waveform(data)],
  ['mesa-de-som.svg', mixer(data)],
  ['faixas-bonus.svg', singles(data)],
]);
console.log(`[ok] ${data.year}: ${data.total} contribuições até ${data.today}`);
