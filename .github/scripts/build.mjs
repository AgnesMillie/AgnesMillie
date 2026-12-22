#!/usr/bin/env node
// Lê o perfil no GitHub, resume o ano vigente e prepara os dados do render.
//
//   GH_TOKEN=... node .github/scripts/build.mjs <perfil> <dados.json>
//
// Também atualiza no README a descrição das imagens de dados, para que os
// números cheguem a quem usa leitor de tela.

import { readFile, writeFile } from 'node:fs/promises';
import { describe, withDescriptions } from './lib/describe.mjs';
import { fetchProfile } from './lib/github.mjs';
import { currentYear, summarize } from './lib/metrics.mjs';

const [login, output] = process.argv.slice(2);
if (!login || !output) {
  console.error('uso: build.mjs <perfil> <dados.json>');
  process.exit(1);
}

const period = currentYear();
const data = summarize(await fetchProfile(login, period, process.env.GH_TOKEN), period, login);
await writeFile(output, JSON.stringify(data));

const readme = await readFile('README.md', 'utf8');
await writeFile('README.md', withDescriptions(readme, describe(data)));
console.log(`[ok] ${data.year}: ${data.total} contribuições até ${data.today}`);
