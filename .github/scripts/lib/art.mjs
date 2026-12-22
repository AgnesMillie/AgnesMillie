// Peças fixas: títulos de faixa, botões, capas dos projetos, instrumentos e encerramento.

import { INK } from './theme.mjs';
import { measure, svg, text, wrap } from './type.mjs';

// ── títulos e botões ──────────────────────────────────────────────────────

/** Título de seção: etiqueta de divisória, com o selo da faixa e o nome. */
export function heading(track, label) {
  const width = Math.ceil(measure(label, 40, 'display')) + 92;
  const body = `<rect width="${width}" height="60" rx="6" fill="${INK.wine}"/>
<circle cx="34" cy="30" r="21" fill="${INK.brass}"/>
${text(track, 34, 37, { size: 20, style: 'bold', anchor: 'middle', fill: INK.wine })}
${text(label, 68, 44, { size: 40, style: 'display', fill: INK.cream })}`;
  return svg(width, 60, `Faixa ${track}: ${label}`, body);
}

export function button(label, { play = false } = {}) {
  const left = play ? 50 : 26;
  const width = Math.ceil(measure(label, 18, 'bold')) + left + 26;
  const icon = play ? `<path d="M26 14.5 V31.5 L40 23 Z" fill="${INK.brass}"/>` : '';
  const body = `<rect width="${width}" height="46" rx="23" fill="${INK.oxblood}"/>${icon}
${text(label, left, 29.5, { size: 18, style: 'bold', fill: INK.cream })}`;
  return svg(width, 46, label, body);
}

// ── capas dos projetos ────────────────────────────────────────────────────
// Um LP saindo da capa. A figura traduz o que o projeto faz em imagem musical.

const SLEEVE = { width: 408, height: 340, top: 42, margin: 26 };

/** Agenda como sequenciador de bateria: cada evento é um passo aceso. */
function sequencerFigure(color, accent) {
  const active = new Set([0, 4, 7, 10, 13, 18, 22, 25, 29]);
  return Array.from({ length: 32 }, (_, i) => {
    const x = 26 + (i % 8) * 45.4;
    const y = 70 + Math.floor(i / 8) * 27;
    const on = active.has(i);
    return `<rect x="${x.toFixed(1)}" y="${y}" width="38" height="20" rx="3" fill="${i === 18 ? accent : color}" fill-opacity="${on ? 1 : 0.18}"/>`;
  }).join('');
}

/** Disponibilidade como medidor de nível: uma barra por verificação, com uma falha. */
function levelFigure(color, accent) {
  return Array.from({ length: 30 }, (_, i) => {
    const down = i === 21;
    const height = down ? 24 : 78 + 24 * Math.sin(i * 0.9) * Math.cos(i * 0.37);
    return `<rect x="${(26 + i * 12.1).toFixed(1)}" y="${(174 - height).toFixed(1)}" width="6.4" height="${height.toFixed(1)}" rx="3.2" fill="${down ? accent : color}"/>`;
  }).join('');
}

/** Código lido como partitura: as notas são o que a análise encontra. */
function scoreFigure(color, accent) {
  const lines = [0, 1, 2, 3, 4].map((i) => `<path d="M26 ${84 + i * 20} H382" stroke="${color}" stroke-opacity=".5" stroke-width="1.5"/>`).join('');
  const note = (x, step, ink) => {
    const y = 164 - step * 10;
    return `<ellipse cx="${x}" cy="${y}" rx="11.5" ry="8.5" transform="rotate(-20 ${x} ${y})" fill="${ink}"/><path d="M${x + 10} ${y - 3} V${y - 52}" stroke="${ink}" stroke-width="3"/>`;
  };
  const beam = (x1, s1, x2, s2) => `<path d="M${x1 + 8.5} ${164 - s1 * 10 - 52} L${x2 + 11.5} ${164 - s2 * 10 - 52} v9 L${x1 + 8.5} ${164 - s1 * 10 - 43} Z" fill="${color}"/>`;
  return `${lines}${note(64, 1, color)}${note(112, 2, color)}${beam(64, 1, 112, 2)}${note(178, 4, accent)}${note(244, 2, color)}${note(292, 3, color)}${beam(244, 2, 292, 3)}${note(350, 1, color)}`;
}

/** Biblioteca de discos, vista de frente. */
function recordsFigure(color, accent) {
  const record = (cx, label) => `<circle cx="${cx}" cy="121" r="64" fill="${INK.vinyl}" stroke="${INK.oxblood}" stroke-width="3"/>
${[54, 45, 36].map((r) => `<circle cx="${cx}" cy="121" r="${r}" fill="none" stroke="${INK.cream}" stroke-opacity=".22"/>`).join('')}
<circle cx="${cx}" cy="121" r="24" fill="${label}"/><circle cx="${cx}" cy="121" r="3.5" fill="${INK.vinyl}"/>`;
  return record(318, INK.copper) + record(204, color) + record(90, accent);
}

const PROJECTS = {
  eventflow: {
    name: 'EventFlow',
    summary: 'Gestão de eventos com autenticação e permissões por papel de acesso.',
    tools: 'NestJS, React, TypeScript, MySQL, Docker',
    colors: [INK.brass, INK.wine, INK.oxblood],
    label: INK.oxblood,
    figure: sequencerFigure,
  },
  'apex-monitor': {
    name: 'Apex Monitor',
    summary: 'Monitoramento da saúde de APIs em microsserviços independentes.',
    tools: 'Node.js, TypeScript, Express, MySQL, Docker',
    colors: [INK.wine, INK.cream, INK.copper],
    label: INK.copper,
    figure: levelFigure,
  },
  'developer-snapshot': {
    name: 'Developer Snapshot',
    summary: 'Análise qualitativa de perfis do GitHub a partir do código público.',
    tools: 'Python, FastAPI, React, TypeScript, Docker',
    colors: [INK.cream, INK.wine, INK.copper],
    label: INK.brass,
    figure: scoreFigure,
  },
  audyn: {
    name: 'Audyn 2.0',
    summary: 'Player de música para desktop, com biblioteca local e playlists.',
    tools: 'Rust, Tauri, React, TypeScript, SQLite',
    colors: [INK.oxblood, INK.cream, INK.brass],
    label: INK.cream,
    figure: recordsFigure,
  },
};

function sleeve({ name, summary, tools, colors: [ground, color, accent], label, figure }) {
  const { width, height, top, margin } = SLEEVE;
  const lines = wrap(summary, width - margin * 2, 17);
  const body = `<circle cx="204" cy="152" r="148" fill="${INK.vinyl}" stroke="${INK.edge}"/>
${[138, 130, 122].map((r) => `<circle cx="204" cy="152" r="${r}" fill="none" stroke="${label}" stroke-opacity=".45"/>`).join('')}
<rect y="${top}" width="${width}" height="${height - top}" rx="5" fill="${ground}"/>
${figure(color, accent)}
${text(name, margin - 1, 236, { size: 44, style: 'display', fill: color })}
${lines.map((line, i) => text(line, margin, 263 + i * 21, { fill: color })).join('\n')}
${text(tools, margin, 318, { size: 15, style: 'bold', fill: color })}`;
  return svg(width, height, `${name}. ${summary} ${tools}.`, body);
}

export const sleeves = () => Object.entries(PROJECTS).map(([id, project]) => [`disco-${id}.svg`, sleeve(project)]);

// ── instrumentos das áreas ────────────────────────────────────────────────

const { brass, copper, cream, oxblood, wine } = INK;
const drum = (cx, cy, r, skin) => `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${skin}" stroke="${wine}" stroke-width="3"/><circle cx="${cx}" cy="${cy}" r="${r - 5}" fill="none" stroke="${wine}" stroke-opacity=".35"/>`;

const INSTRUMENTS = {
  // Teclado: melodia e base nas duas mãos.
  teclado: ['Teclado', `${[0, 1, 2, 3, 4].map((i) => `<rect x="${20 + i * 11.4}" y="28" width="10.2" height="42" rx="1.5" fill="${i === 3 ? copper : cream}"/>`).join('')}
${[0, 1, 3].map((i) => `<rect x="${28 + i * 11.4}" y="28" width="6.4" height="25" rx="1" fill="${wine}"/>`).join('')}`],
  // Bateria vista de cima: o que sustenta o andamento.
  bateria: ['Bateria', `${drum(48, 61, 18, cream)}${drum(37, 33, 11, copper)}${drum(60, 33, 11, copper)}${drum(75, 50, 11, brass)}${drum(21, 50, 11, brass)}`],
  // Sintetizador: osciladores e controles.
  sintetizador: ['Sintetizador', `<path d="M20 38 q7 -20 14 0 t14 0 t14 0 t14 0" fill="none" stroke="${brass}" stroke-width="4" stroke-linecap="round"/>
${[30, 48, 66].map((cx, i) => `<circle cx="${cx}" cy="62" r="7.5" fill="${i === 1 ? copper : cream}"/><path d="M${cx} 62 L${cx + [-4, 0, 4][i]} ${[57, 55.5, 57][i]}" stroke="${wine}" stroke-width="2.5"/>`).join('')}`],
  // Caixa de discos: o acervo em ordem.
  acervo: ['Caixa de discos', `${[[24, brass], [32, cream], [40, copper], [48, cream], [56, brass], [64, copper]].map(([x, ink], i) => `<rect x="${x}" y="${i % 2 ? 26 : 30}" width="6.5" height="36" fill="${ink}"/>`).join('')}
<path d="M19 48 H77 V71 H19 Z" fill="${oxblood}"/><rect x="39" y="55" width="18" height="5" rx="2.5" fill="${wine}"/>`],
  // Plugue P10: liga um equipamento ao outro.
  plugue: ['Plugue de áudio', `<g transform="rotate(-45 48 48)"><path d="M22 48 H2" stroke="${copper}" stroke-width="6"/>
<rect x="18" y="38" width="28" height="20" rx="4" fill="${cream}"/><rect x="14" y="43" width="6" height="10" fill="${copper}"/>
<path d="M46 43 H72 L76 45 L84 48 L76 51 L72 53 H46 Z" fill="${brass}"/><path d="M56 43 v10 M67 43 v10" stroke="${wine}" stroke-width="3"/></g>`],
  // Fones: o ponto em que alguém escuta.
  fones: ['Fones de ouvido', `<path d="M25 56 V48 a23 23 0 0 1 46 0 V56" fill="none" stroke="${cream}" stroke-width="5"/>
<rect x="18" y="50" width="15" height="24" rx="6" fill="${copper}"/><rect x="63" y="50" width="15" height="24" rx="6" fill="${copper}"/>`],
};

export const instruments = () =>
  Object.entries(INSTRUMENTS).map(([id, [title, drawing]]) => [
    `instrumento-${id}.svg`,
    // A margem direita afasta o texto, já que o GitHub ignora CSS.
    svg(104, 84, title, `<g transform="scale(.875)"><circle cx="48" cy="48" r="47" fill="${wine}" stroke="${INK.edge}"/>${drawing}</g>`),
  ]);

// ── encerramento ──────────────────────────────────────────────────────────

/** Café visto de cima, do mesmo ponto de vista do toca-discos da capa. */
function coffee(cx, cy) {
  return `<circle cx="${cx}" cy="${cy}" r="82" fill="${brass}"/><circle cx="${cx}" cy="${cy}" r="67" fill="none" stroke="${wine}" stroke-opacity=".25" stroke-width="2"/>
<rect x="${cx + 34}" y="${cy - 9}" width="40" height="18" rx="9" fill="${cream}" transform="rotate(-35 ${cx} ${cy})"/>
<circle cx="${cx}" cy="${cy}" r="51" fill="${cream}"/><circle cx="${cx}" cy="${cy}" r="43" fill="#4A2417"/>
<path d="M${cx - 30} ${cy + 10} A32 32 0 0 1 ${cx + 6} ${cy - 31}" fill="none" stroke="${copper}" stroke-width="5" stroke-linecap="round"/>`;
}

export function outro() {
  const quote = 'O conhecimento compartilhado é o único bem que cresce ao ser distribuído.';
  const lines = wrap(quote, 520, 28);
  const body = `<rect width="840" height="236" rx="8" fill="${wine}"/>
${text('Fim do lado B', 35, 92, { size: 72, style: 'display', fill: cream })}
${lines.map((line, i) => text(line, 37, 142 + i * 37, { size: 28, fill: INK.muted })).join('\n')}
${coffee(712, 118)}`;
  return svg(840, 236, `Fim do lado B. ${quote}`, body);
}
