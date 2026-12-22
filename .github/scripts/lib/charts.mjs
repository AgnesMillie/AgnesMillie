// Peças de dados: a capa com o disco do ano e os quatro quadros de números.

import { INK } from './theme.mjs';
import { measure, svg, text, wrap } from './type.mjs';

const MONTHS = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'];
// Os quadros têm 412 de largura e reservam o respiro à direita e embaixo, porque
// no README eles fluem lado a lado ou empilhados conforme a tela.
const PANEL = 412;
const INNER = 388;

const integer = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 });
const decimal = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 });

function longDate(date) {
  const [year, month, day] = date.split('-').map(Number);
  return `${day === 1 ? '1º' : day} de ${MONTHS[month - 1]} de ${year}`;
}

// ── capa ──────────────────────────────────────────────────────────────────

/** Um traço por dia, em volta do disco. O comprimento cresce com a atividade. */
function yearGroove(days, cx, cy) {
  const radius = 134;
  const reach = 48;
  const peak = Math.sqrt(Math.max(1, ...days.map((day) => day.count ?? 0)));
  const strokes = { active: '', quiet: '', future: '' };
  let today = '';
  days.forEach(({ count: value }, i) => {
    const angle = (i / days.length) * 2 * Math.PI - Math.PI / 2;
    const half = value ? 3 + (reach - 3) * (Math.sqrt(value) / peak) : 1.4;
    const at = (r) => `${(cx + r * Math.cos(angle)).toFixed(1)} ${(cy + r * Math.sin(angle)).toFixed(1)}`;
    const stroke = `M${at(radius - half)}L${at(radius + half)}`;
    if (value === null) strokes.future += stroke;
    else if (value === 0) strokes.quiet += stroke;
    else strokes.active += stroke;
    if (value !== null && days[i + 1]?.count == null) today = `M${at(radius - reach)}L${at(radius + reach)}`;
  });
  return `<g fill="none" stroke-linecap="round" stroke-width="1.7">
<path d="${strokes.future}" stroke="${INK.ivory}" stroke-opacity=".22"/>
<path d="${strokes.quiet}" stroke="${INK.ivory}" stroke-opacity=".55"/>
<path d="${strokes.active}" stroke="${INK.ivory}"/>
<path d="${today}" stroke="${INK.ochre}" stroke-width="2.4"/>
</g>`;
}

export function hero(data, { name, role }) {
  const [width, height, cx, cy, r] = [846, 420, 636, 210, 198];
  const rings = [192, 186, 82, 78].map((ring) => `<circle cx="${cx}" cy="${cy}" r="${ring}" fill="none" stroke="${INK.ivory}" stroke-opacity=".13"/>`).join('');
  const sheen = [-38, 142]
    .map((angle) => `<path transform="rotate(${angle} ${cx} ${cy})" d="M${cx} ${cy} L${cx + r} ${cy - 40} A${r} ${r} 0 0 1 ${cx + r} ${cy + 40} Z" fill="${INK.ivory}" fill-opacity=".035"/>`)
    .join('');
  const total = integer.format(data.total);

  const body = `<rect width="560" height="${height}" rx="6" fill="${INK.crimson}"/>
${name.map((word, i) => text(word, 34, 152 + i * 166, { size: 172, style: 'display', fill: INK.ivory })).join('\n')}
${text(role, 38, 374, { size: 26, style: 'bold', fill: INK.ivory })}
<circle cx="${cx}" cy="${cy}" r="${r}" fill="${INK.vinyl}" stroke="#4A4154" stroke-width="1.5"/>
${rings}
<g class="disc">${yearGroove(data.days, cx, cy)}</g>
${sheen}
<circle cx="${cx}" cy="${cy}" r="72" fill="${INK.ochre}"/>
${text(data.year, cx, cy - 13, { size: 50, style: 'display', anchor: 'middle', fill: INK.vinyl })}
<circle cx="${cx}" cy="${cy}" r="4.5" fill="${INK.vinyl}"/>
${text(total, cx, cy + 34, { size: 30, style: 'display', anchor: 'middle', fill: INK.vinyl })}
${text('contribuições', cx, cy + 51, { size: 14.5, style: 'bold', anchor: 'middle', fill: INK.vinyl })}`;

  const style = `.disc{transform-origin:${cx}px ${cy}px;animation:spin 90s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}@media (prefers-reduced-motion:reduce){.disc{animation:none}}`;
  return svg(width, height, `${name.join(' ')}, ${role}. ${total} contribuições em ${data.year}, um traço no disco para cada dia do ano.`, body, style);
}

// ── quadros ───────────────────────────────────────────────────────────────

const HEIGHT = { top: 336, bottom: 252 };

export function totals(data, theme) {
  const number = integer.format(data.total);
  const size = Math.min(150, (150 * INNER) / measure(number, 150, 'display'));
  const rowTop = 300 - data.breakdown.length * 25;
  const rows = data.breakdown.map(({ label, value }, i) => {
    const y = rowTop + 14 + i * 25;
    return `${text(label, 0, y, { fill: theme.muted })}${text(integer.format(value), INNER, y, { style: 'bold', anchor: 'end', fill: theme.text })}`;
  });
  const described = data.breakdown.map(({ label, value }) => `${label}: ${value}`).join('. ');
  const body = `${text(number, -4, 108, { size, style: 'display', fill: theme.crimson })}
${text(`contribuições em ${data.year}`, 0, 139, { size: 20, style: 'bold', fill: theme.text })}
${rows.join('\n')}`;
  return svg(PANEL, HEIGHT.top, `${number} contribuições em ${data.year}. ${described}.`, body);
}

export function monthly(data, theme) {
  const [top, base, slot, bar] = [66, 266, INNER / 12, 22];
  const peak = Math.max(1, ...data.months.map((value) => value ?? 0));
  const current = data.months.findLastIndex((value) => value !== null);
  const best = data.months.indexOf(peak);
  const columns = data.months.map((value, i) => {
    const x = i * slot + (slot - bar) / 2;
    const middle = x + bar / 2;
    const initial = text(MONTHS[i][0].toUpperCase(), middle, base + 24, { size: 15, anchor: 'middle', style: i === current ? 'bold' : 'text', fill: i === current ? theme.text : theme.muted });
    if (!value) return initial;
    const height = Math.max(3, (value / peak) * (base - top));
    const radius = Math.min(4, height);
    const y = base - height;
    const column = `<path d="M${x} ${base} V${y + radius} Q${x} ${y} ${x + radius} ${y} H${x + bar - radius} Q${x + bar} ${y} ${x + bar} ${y + radius} V${base} Z" fill="${i === current ? theme.ochre : theme.crimson}"/>`;
    const label = i === current || i === best ? text(integer.format(value), middle, y - 8, { size: 15.5, style: 'bold', anchor: 'middle', fill: theme.text }) : '';
    return column + label + initial;
  });
  const described = data.months.map((value, i) => (value === null ? null : `${MONTHS[i]} ${value}`)).filter(Boolean).join(', ');
  const body = `${text('Contribuições por mês', 0, 18, { size: 20, style: 'bold', fill: theme.text })}
<rect y="${base}" width="${INNER}" height="1.5" fill="${theme.line}"/>
${columns.join('\n')}`;
  return svg(PANEL, HEIGHT.top, `Contribuições por mês em ${data.year}: ${described}.`, body);
}

export function rhythm(data, theme) {
  const [, month, day] = data.best.date.split('-').map(Number);
  const facts = [
    [integer.format(data.activeDays), data.activeDays === 1 ? 'dia com atividade' : 'dias com atividade'],
    [integer.format(data.longest), data.longest === 1 ? 'dia na maior sequência' : 'dias na maior sequência'],
    [integer.format(data.best.count), data.best.count ? `no melhor dia, ${day === 1 ? '1º' : day} de ${MONTHS[month - 1]}` : 'no melhor dia'],
    [decimal.format(data.weekly), 'por semana, em média'],
  ];
  const cells = facts.map(([value, label], i) => {
    const x = (i % 2) * 200;
    const y = Math.floor(i / 2) * 98;
    const lines = wrap(label, 184, 17);
    return `${text(value, x - 1, y + 46, { size: 58, style: 'display', fill: theme.violet })}
${lines.map((line, n) => text(line, x, y + 73 + n * 20, { fill: theme.muted })).join('')}`;
  });
  const body = `${cells.join('\n')}
${text(`Até ${longDate(data.today)}`, 0, 226, { size: 15.5, fill: theme.muted })}`;
  return svg(PANEL, HEIGHT.bottom, `Ritmo de ${data.year}. ${facts.map((fact) => fact.join(' ')).join('. ')}. Dados até ${longDate(data.today)}.`, body);
}

export function languages(data, theme) {
  const [labelWidth, trackWidth] = [112, 212];
  const peak = data.languages[0]?.share ?? 1;
  const rows = data.languages.map(({ name, share }, i) => {
    const y = 62 + i * 38;
    const width = Math.max(4, (share / peak) * trackWidth);
    return `${text(name, 0, y, { fill: theme.text })}
<rect x="${labelWidth}" y="${y - 12}" width="${width.toFixed(1)}" height="13" rx="4" fill="${theme.ochre}"/>
${text(`${integer.format(share * 100)}%`, INNER, y, { style: 'bold', anchor: 'end', fill: theme.text })}`;
  });
  const described = data.languages.map(({ name, share }) => `${name} ${integer.format(share * 100)}%`).join(', ');
  const body = `${text('Linguagens nos projetos públicos', 0, 18, { size: 20, style: 'bold', fill: theme.text })}
${rows.join('\n')}`;
  return svg(PANEL, HEIGHT.bottom, `Linguagens nos projetos públicos: ${described}.`, body);
}

