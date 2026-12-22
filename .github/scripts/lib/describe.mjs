// Texto alternativo das imagens de dados.

const MONTHS = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'];
const integer = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 });
const decimal = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 });
const ESCAPES = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' };

export const longDate = (date) => `${Number(date.slice(8))}${date.endsWith('-01') ? 'º' : ''} de ${MONTHS[Number(date.slice(5, 7)) - 1]}`;

export function describe(data) {
  const breakdown = data.breakdown.map(({ label, value }) => `${label}: ${integer.format(value)}.`).join(' ');
  const languages = data.languages.map(({ name, share }) => `${name} ${integer.format(share * 100)}%`).join(', ');
  return {
    'capa.svg': `Agnes Millie, Engenharia de Software Sênior. Mesa de escuta vista de cima, com café e um toca-discos. No disco, cada lâmina em relevo é um dia de ${data.year}, e a agulha está em ${longDate(data.today)}.`,
    'rotacao.webp': `Visor de amplificador: ${integer.format(data.total)} contribuições em ${data.year}, até ${longDate(data.today)}. ${breakdown}`.trim(),
    'mesa-de-som.webp': `Mesa de som com uma linguagem por canal: ${languages}.`,
    'faixas-bonus.webp': `Recordes de ${data.year} em compactos: ${data.activeDays} dias ativos, ${data.longest} dias seguidos, ${integer.format(data.best.count)} contribuições no melhor dia (${longDate(data.best.date)}) e média de ${decimal.format(data.weekly)} por semana.`,
  };
}

/** Troca o `alt` de cada imagem de profile/. Falha se alguma sumir do README. */
export function withDescriptions(readme, descriptions) {
  let result = readme;
  for (const [file, description] of Object.entries(descriptions)) {
    const pattern = new RegExp(`(<img src="\\./profile/${file.replace('.', '\\.')}"[^>]*? alt=")[^"]*(")`);
    if (!pattern.test(result)) throw new Error(`imagem ausente do README: profile/${file}`);
    const safe = description.replace(/[&<>"]/g, (char) => ESCAPES[char]);
    result = result.replace(pattern, (_, before, after) => before + safe + after);
  }
  return result;
}
