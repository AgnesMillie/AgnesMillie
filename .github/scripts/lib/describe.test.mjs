import assert from 'node:assert/strict';
import test from 'node:test';
import { describe, longDate, withDescriptions } from './describe.mjs';

const data = {
  year: 2027,
  today: '2027-01-01',
  total: 1234,
  breakdown: [{ label: 'Pull requests', value: 2 }],
  languages: [{ name: 'C#', share: 0.5 }],
  activeDays: 1,
  longest: 1,
  best: { date: '2027-01-01', count: 3 },
  weekly: 8.57,
};
const files = ['capa.svg', 'rotacao.webp', 'mesa-de-som.webp', 'faixas-bonus.webp'];
const readme = files.map((file) => `<img src="./profile/${file}" width="100%" alt="antigo">`).join('\n');

test('datas por extenso, com ordinal no dia 1º', () => {
  assert.equal(longDate('2027-01-01'), '1º de janeiro');
  assert.equal(longDate('2026-12-21'), '21 de dezembro');
});

test('troca só o texto alternativo e preserva o resto', () => {
  const result = withDescriptions(readme, describe(data));
  assert.ok(!result.includes('antigo'));
  assert.match(result, /rotacao\.webp" width="100%" alt="[^"]*1\.234 contribuições em 2027, até 1º de janeiro\. Pull requests: 2\."/);
  assert.equal(withDescriptions(result, describe(data)), result);
});

test('escapa aspas e sinais, e avisa quando falta uma imagem', () => {
  assert.match(withDescriptions('<img src="./profile/capa.svg" alt="">', { 'capa.svg': 'a "b" <c> $1' }), /alt="a &quot;b&quot; &lt;c&gt; \$1"/);
  assert.throws(() => withDescriptions('', describe(data)), /imagem ausente/);
});
