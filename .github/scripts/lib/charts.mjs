// Peças de dados: toca-discos da capa, forma de onda, mesa de som e compactos.
// Todas têm 840 de largura e nenhum texto abaixo de 26, para continuarem
// legíveis quando a imagem encolhe na tela do celular.

import { INK } from './theme.mjs';
import { measure, svg, text } from './type.mjs';

const WIDTH = 840;
const MARGIN = 36;
const MONTHS = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'];

const integer = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 });
const decimal = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 });
const longDate = (date) => `${Number(date.slice(8))}${date.endsWith('-01') ? 'º' : ''} de ${MONTHS[Number(date.slice(5, 7)) - 1]}`;
const f = (n) => n.toFixed(1);
const ground = (height) => `<rect width="${WIDTH}" height="${height}" rx="8" fill="${INK.wine}"/>`;

// ── capa ──────────────────────────────────────────────────────────────────

const DISC = { x: 588, y: 220, radius: 182, ring: 134, reach: 40 };
const PIVOT = { x: 784, y: 66 };
const NEEDLE = 22; // ângulo, em graus, em que a agulha toca o disco

/** Ponto do disco em coordenadas polares. */
function polar(angle, radius) {
  const rad = (angle * Math.PI) / 180;
  return [DISC.x + radius * Math.cos(rad), DISC.y + radius * Math.sin(rad)];
}

/**
 * Um traço por dia do ano. O disco gira no sentido horário, então o que já tocou
 * fica adiante da agulha e o que falta tocar vem atrás: hoje está sob a agulha.
 */
function dayGrooves(days, today) {
  const peak = Math.max(1, ...days.map((day) => day.count ?? 0));
  const current = days.findIndex((day) => day.date === today);
  let played = '';
  let ahead = '';
  days.forEach(({ count }, i) => {
    const angle = NEEDLE + ((current - i) * 360) / days.length;
    const half = count ? 5 + Math.sqrt(count / peak) * (DISC.reach - 5) : 1.6;
    const [x1, y1] = polar(angle, DISC.ring - half);
    const [x2, y2] = polar(angle, DISC.ring + half);
    const stroke = `M${f(x1)} ${f(y1)}L${f(x2)} ${f(y2)}`;
    if (count === null) ahead += stroke;
    else played += stroke;
  });
  return `<path d="${played}" stroke="${INK.cream}" stroke-width="1.7"/>${ahead ? `<path d="${ahead}" stroke="${INK.cream}" stroke-opacity=".35" stroke-width="1.7"/>` : ''}`;
}

function tonearm() {
  const [x, y] = polar(NEEDLE, DISC.ring);
  const angle = (Math.atan2(y - PIVOT.y, x - PIVOT.x) * 180) / Math.PI;
  const length = Math.hypot(x - PIVOT.x, y - PIVOT.y);
  return `<circle cx="${PIVOT.x}" cy="${PIVOT.y}" r="25" fill="${INK.wine}"/>
<g class="arm"><g transform="translate(${PIVOT.x} ${PIVOT.y}) rotate(${f(angle)})">
<rect x="-34" y="-9" width="24" height="18" rx="3" fill="${INK.brass}"/>
<path d="M-12 0 H${f(length - 26)}" stroke="${INK.brass}" stroke-width="7"/>
<rect x="${f(length - 34)}" y="-9" width="34" height="18" rx="3" fill="${INK.brass}"/>
<circle r="12" fill="${INK.brass}"/><circle r="4.5" fill="${INK.wine}"/>
</g></g>`;
}

export function hero(data, { name, role }) {
  const height = 440;
  const size = 330 / Math.max(...name.map((word) => measure(word, 1, 'display')));
  const { x, y, radius } = DISC;
  // Um único movimento, ao abrir a página: o disco desacelera e o braço pousa.
  const style = `@media (prefers-reduced-motion:no-preference){
.disc{transform-origin:${x}px ${y}px;animation:spin 4s cubic-bezier(.12,.6,.2,1) both}
.arm{transform-origin:${PIVOT.x}px ${PIVOT.y}px;animation:drop 2.4s cubic-bezier(.5,0,.2,1) both}
@keyframes spin{from{transform:rotate(-540deg)}}
@keyframes drop{from{transform:rotate(-24deg)}}}`;
  const body = `${ground(height)}
<rect x="392" y="22" width="426" height="396" rx="14" fill="${INK.oxblood}"/>
<circle cx="${x}" cy="${y}" r="${radius + 6}" fill="${INK.wine}"/>
<circle cx="${x}" cy="${y}" r="${radius}" fill="${INK.vinyl}"/>
${[177, 90, 86].map((r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="${INK.groove}"/>`).join('')}
<g class="disc">${dayGrooves(data.days, data.today)}</g>
<circle cx="${x}" cy="${y}" r="80" fill="${INK.brass}"/>
${text(data.year, x, y - 14, { size: 60, style: 'display', anchor: 'middle', fill: INK.wine })}
<circle cx="${x}" cy="${y}" r="5.5" fill="${INK.wine}"/>
${text('Lado A', x, y + 40, { size: 28, style: 'bold', anchor: 'middle', fill: INK.wine })}
<path d="M792 292 V392" stroke="${INK.wine}" stroke-width="5" stroke-linecap="round"/><rect x="780" y="332" width="24" height="13" rx="3" fill="${INK.cream}"/>
<circle cx="418" cy="392" r="11" fill="${INK.brass}"/>
${tonearm()}
${name.map((word, i) => text(word, 34, 156 + i * 150, { size, style: 'display', fill: INK.cream })).join('\n')}
${role.map((line, i) => text(line, 37, 364 + i * 36, { size: 29, style: 'bold', fill: INK.brass })).join('\n')}`;
  const title = `${name.join(' ')}, ${role.join(' ')}. Toca-discos com um disco em que cada traço é um dia de ${data.year}. A agulha está em ${longDate(data.today)}.`;
  return svg(WIDTH, height, title, body, style);
}

// ── rotação ───────────────────────────────────────────────────────────────

/** O ano como forma de onda: uma barra por semana, com o cursor na semana atual. */
export function waveform(data) {
  const rows = data.breakdown.length;
  const top = Math.max(196, 30 + rows * 40);
  const [center, reach] = [top + 122, 84];
  const height = center + reach + 66;
  const pitch = (WIDTH - MARGIN * 2) / data.weeks.length;
  const peak = Math.max(1, ...data.weeks.map((week) => week ?? 0));
  const current = data.weeks.findLastIndex((week) => week !== null);
  const loudest = data.weeks.indexOf(peak);
  const at = (week) => MARGIN + (week + 0.5) * pitch;

  const bars = data.weeks.map((week, i) => {
    const half = week ? 5 + (week / peak) * (reach - 5) : 2.5;
    const fill = week === null ? INK.groove : i === current ? INK.brass : INK.copper;
    return `<rect x="${f(at(i) - 4)}" y="${f(center - half)}" width="8" height="${f(half * 2)}" rx="${week ? 4 : 2.5}" fill="${fill}"/>`;
  });
  const months = MONTHS.map((month, i) => {
    const middle = (Date.UTC(data.year, i, 15) - Date.UTC(data.year, 0, 1)) / 86_400_000 / data.days.length;
    const now = i === Number(data.today.slice(5, 7)) - 1;
    return text(month[0].toUpperCase(), MARGIN + middle * (WIDTH - MARGIN * 2), height - 22, { size: 26, style: now ? 'bold' : 'text', anchor: 'middle', fill: now ? INK.brass : INK.muted });
  });
  const breakdown = data.breakdown.map(({ label, value }, i) => {
    const y = 62 + i * 40;
    return `${text(label, 452, y, { size: 28, fill: INK.muted })}${text(integer.format(value), WIDTH - MARGIN, y, { size: 28, style: 'bold', anchor: 'end', fill: INK.cream })}`;
  });

  const body = `${ground(height)}
${text(integer.format(data.total), MARGIN - 3, 116, { size: 112, style: 'display', fill: INK.brass })}
${text(`contribuições em ${data.year}`, MARGIN, 156, { size: 28, style: 'bold', fill: INK.cream })}
${text(`até ${longDate(data.today)}`, MARGIN, 191, { size: 26, fill: INK.muted })}
${breakdown.join('\n')}
${bars.join('\n')}
${data.total ? text(integer.format(peak), at(loudest), center - reach - 10, { size: 26, style: 'bold', anchor: 'middle', fill: INK.cream }) : ''}
${months.join('\n')}`;
  const detail = data.breakdown.map(({ label, value }) => `${label}: ${integer.format(value)}`).join('. ');
  return svg(WIDTH, height, `${integer.format(data.total)} contribuições em ${data.year}, até ${longDate(data.today)}. ${detail}. Semana mais intensa: ${integer.format(peak)}.`, body);
}

// ── instrumentos ──────────────────────────────────────────────────────────

/** Linguagens como canais de uma mesa de som: quanto mais alto, mais presente. */
export function mixer(data) {
  const height = 344;
  const [top, travel] = [104, 160];
  const channel = (WIDTH - MARGIN * 2) / Math.max(1, data.languages.length);
  const peak = data.languages[0]?.share || 1;
  const channels = data.languages.map(({ name, share }, i) => {
    const x = MARGIN + channel * (i + 0.5);
    const y = top + travel * (1 - share / peak);
    const ticks = Array.from({ length: 9 }, (_, n) => `M${f(x - 34)} ${top + n * 20}h${n % 4 ? 8 : 14}M${f(x + 34)} ${top + n * 20}h${n % 4 ? -8 : -14}`).join('');
    return `${text(`${integer.format(share * 100)}%`, x, 68, { size: 50, style: 'display', anchor: 'middle', fill: INK.brass })}
<path d="${ticks}" stroke="${INK.groove}" stroke-width="2"/>
<path d="M${f(x)} ${top} V${top + travel}" stroke="${INK.vinyl}" stroke-width="9" stroke-linecap="round"/>
<path d="M${f(x)} ${f(y)} V${top + travel}" stroke="${INK.copper}" stroke-width="9" stroke-linecap="round"/>
<rect x="${f(x - 23)}" y="${f(y - 12)}" width="46" height="24" rx="4" fill="${INK.cream}"/><path d="M${f(x - 23)} ${f(y)} h46" stroke="${INK.oxblood}" stroke-width="3"/>
${text(name, x, height - 26, { size: Math.min(27, (27 * (channel - 8)) / measure(name, 27)), anchor: 'middle', fill: INK.cream })}`;
  });
  const described = data.languages.map(({ name, share }) => `${name} ${integer.format(share * 100)}%`).join(', ');
  return svg(WIDTH, height, `Linguagens nos projetos públicos: ${described}.`, `${ground(height)}\n${channels.join('\n')}`);
}

// ── faixas bônus ──────────────────────────────────────────────────────────

/** Recordes do ano, cada um no selo de um compacto. */
export function singles(data) {
  const height = 306;
  const slot = (WIDTH - MARGIN * 2) / 4;
  const facts = [
    [integer.format(data.activeDays), 'dias ativos', INK.copper],
    [integer.format(data.longest), 'dias seguidos', INK.brass],
    [integer.format(data.best.count), 'no melhor dia', INK.cream],
    [decimal.format(data.weekly), 'por semana', INK.copper],
  ];
  const discs = facts.map(([value, caption, label], i) => {
    const [x, y] = [MARGIN + slot * (i + 0.5), 122];
    const size = Math.min(56, (56 * 88) / measure(value, 56, 'display'));
    return `<circle cx="${x}" cy="${y}" r="88" fill="${INK.vinyl}"/>
${[81, 74, 67].map((r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="${INK.groove}"/>`).join('')}
<circle cx="${x}" cy="${y}" r="58" fill="${label}"/>
${text(value, x, y + size * 0.35, { size, style: 'display', anchor: 'middle', fill: INK.wine })}
${text(caption, x, 258, { size: 27, anchor: 'middle', fill: INK.cream })}`;
  });
  const title = `Recordes de ${data.year}. ${facts.map(([value, caption]) => `${value} ${caption}`).join('. ')}. Melhor dia: ${longDate(data.best.date)}.`;
  return svg(WIDTH, height, title, `${ground(height)}\n${discs.join('\n')}`);
}
