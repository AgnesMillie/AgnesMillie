// Peças fixas: títulos, botões, capas dos projetos e símbolos das áreas.

import { INK } from './theme.mjs';
import { measure, svg, text, wrap } from './type.mjs';

// ── títulos e botões ──────────────────────────────────────────────────────

export function heading(label, theme) {
  const width = Math.ceil(measure(label, 46, 'display')) + 4;
  return svg(width, 48, label, text(label, 1, 39, { size: 46, style: 'display', fill: theme.text }));
}

export function button(label, theme, { filled = false } = {}) {
  const width = Math.ceil(measure(label, 18, 'bold')) + 48;
  const shape = filled
    ? `<rect width="${width}" height="46" rx="23" fill="${INK.crimson}"/>`
    : `<rect x="1" y="1" width="${width - 2}" height="44" rx="22" fill="none" stroke="${theme.muted}" stroke-width="1.5"/>`;
  const label$ = text(label, width / 2, 29.5, { size: 18, style: 'bold', anchor: 'middle', fill: filled ? INK.ivory : theme.text });
  return svg(width, 46, label, shape + label$);
}

// ── capas dos projetos ────────────────────────────────────────────────────
// Cada capa traduz o que o projeto faz em uma figura simples, como nas capas
// de jazz de duas cores.

const COVER = { width: 412, height: 312, margin: 26 };

/** Agenda: semanas de um mês, com os dias de evento preenchidos. */
function calendarFigure(color, accent) {
  const events = new Set([4, 9, 10, 17, 19, 25]);
  return Array.from({ length: 28 }, (_, i) => {
    const cx = 45 + (i % 7) * 53.6;
    const cy = 40 + Math.floor(i / 7) * 33;
    return events.has(i)
      ? `<circle cx="${cx}" cy="${cy}" r="12.5" fill="${i === 17 ? accent : color}"/>`
      : `<circle cx="${cx}" cy="${cy}" r="3" fill="${color}"/>`;
  }).join('');
}

/** Histórico de disponibilidade: uma barra por verificação, com uma falha. */
function uptimeFigure(color, accent) {
  return Array.from({ length: 30 }, (_, i) => {
    const down = i === 21;
    const height = down ? 34 : 118;
    return `<rect x="${26 + i * 12.2}" y="${144 - height}" width="6.2" height="${height}" rx="3.1" fill="${down ? accent : color}"/>`;
  }).join('');
}

/** Obturador: seis lâminas em torno da abertura. */
function apertureFigure(color, accent) {
  const blades = Array.from({ length: 6 }, (_, i) => {
    const point = (angle, radius) => {
      const rad = ((angle + i * 60) * Math.PI) / 180;
      return `${(206 + radius * Math.cos(rad)).toFixed(1)} ${(86 + radius * Math.sin(rad)).toFixed(1)}`;
    };
    return `<path d="M${point(0, 28)} L${point(47, 68)} A68 68 0 0 1 ${point(101, 68)} L${point(60, 28)} Z" fill="${color}"/>`;
  }).join('');
  const corner = (x, y, dx, dy) => `<path d="M${x + dx} ${y} H${x} V${y + dy}" fill="none" stroke="${color}" stroke-width="4"/>`;
  return `${blades}<circle cx="206" cy="86" r="13" fill="${accent}"/>
${corner(28, 28, 26, 26)}${corner(384, 28, -26, 26)}${corner(28, 144, 26, -26)}${corner(384, 144, -26, -26)}`;
}

/** Discos sobrepostos, saindo pela borda como em uma pilha de LPs. */
function recordsFigure(color, accent) {
  const record = (cx, label) => `<circle cx="${cx}" cy="70" r="92" fill="${INK.vinyl}"/>
${[80, 68, 56, 44].map((r) => `<circle cx="${cx}" cy="70" r="${r}" fill="none" stroke="${color}" stroke-opacity=".28"/>`).join('')}
<circle cx="${cx}" cy="70" r="31" fill="${label}"/><circle cx="${cx}" cy="70" r="4" fill="${INK.vinyl}"/>
<circle cx="${cx}" cy="70" r="92" fill="none" stroke="${INK.crimson}" stroke-width="3"/>`;
  return record(330, INK.violet) + record(220, color) + record(110, accent);
}

const PROJECTS = {
  eventflow: {
    name: 'EventFlow',
    summary: 'Gestão de eventos com autenticação e permissões por papel de acesso.',
    tools: 'NestJS, React, TypeScript, MySQL, Docker',
    colors: [INK.ochre, INK.night, INK.crimson],
    figure: calendarFigure,
  },
  'apex-monitor': {
    name: 'Apex Monitor',
    summary: 'Monitoramento da saúde de APIs em microsserviços independentes.',
    tools: 'Node.js, TypeScript, Express, MySQL, Docker',
    colors: [INK.night, INK.ivory, INK.ochre],
    figure: uptimeFigure,
  },
  'developer-snapshot': {
    name: 'Developer Snapshot',
    summary: 'Análise qualitativa de perfis do GitHub a partir do código público.',
    tools: 'Python, FastAPI, React, TypeScript, Docker',
    colors: [INK.violet, INK.ivory, INK.ochre],
    figure: apertureFigure,
  },
  audyn: {
    name: 'Audyn 2.0',
    summary: 'Player de música para desktop, com biblioteca local e playlists.',
    tools: 'Rust, Tauri, React, TypeScript, SQLite',
    colors: [INK.crimson, INK.ivory, INK.ochre],
    figure: recordsFigure,
  },
};

function cover({ name, summary, tools, colors: [ground, color, accent], figure }) {
  const { width, height, margin } = COVER;
  const lines = wrap(summary, width - margin * 2, 17);
  const body = `<clipPath id="c"><rect width="${width}" height="${height}" rx="6"/></clipPath>
<g clip-path="url(#c)"><rect width="${width}" height="${height}" fill="${ground}"/>
${figure(color, accent)}</g>
${text(name, margin - 1, 212, { size: 50, style: 'display', fill: color })}
${lines.map((line, i) => text(line, margin, 240 + i * 22, { size: 17, fill: color })).join('\n')}
${text(tools, margin, 292, { size: 15.5, style: 'bold', fill: color })}`;
  return svg(width, height, `${name}: ${summary} ${tools}.`, body);
}

export const covers = () => Object.entries(PROJECTS).map(([id, project]) => [`projeto-${id}.svg`, cover(project)]);

// ── símbolos das áreas ────────────────────────────────────────────────────
// Tons médios, com contraste suficiente sobre branco e sobre preto. A sobra da
// imagem à direita e embaixo mantém o texto alinhado ao lado do símbolo.

const TONE = { crimson: '#CB3F53', ochre: '#C08423', violet: '#8570BD' };

const SYMBOLS = {
  'full-stack': `<rect x="4" y="4" width="34" height="34" fill="${TONE.violet}"/><circle cx="36" cy="36" r="17" fill="${TONE.crimson}"/>`,
  devops: `<rect x="3" y="38" width="50" height="13" fill="${TONE.crimson}"/><rect x="3" y="21.5" width="32" height="13" fill="${TONE.ochre}"/><rect x="38.5" y="21.5" width="14.5" height="13" fill="${TONE.violet}"/><rect x="3" y="5" width="14.5" height="13" fill="${TONE.violet}"/>`,
  ia: `<path d="M12 44 L28 12 L44 44 Z" fill="none" stroke="${TONE.violet}" stroke-width="4"/><circle cx="28" cy="12" r="9" fill="${TONE.ochre}"/><circle cx="12" cy="44" r="9" fill="${TONE.crimson}"/><circle cx="44" cy="44" r="9" fill="${TONE.crimson}"/>`,
  dados: [6, 22, 38].map((y, i) => `<path d="M4 ${y} H52 A24 13 0 0 1 4 ${y} Z" fill="${[TONE.ochre, TONE.crimson, TONE.violet][i]}"/>`).join(''),
  integracao: `<path d="M27 6 A22 22 0 0 0 27 50 Z" fill="${TONE.crimson}"/><path d="M31 6 A22 22 0 0 1 31 50 Z" fill="${TONE.ochre}"/><rect x="17" y="25" width="24" height="6" fill="${TONE.violet}"/>`,
  interface: `<rect x="4" y="4" width="22" height="22" fill="${TONE.crimson}"/><circle cx="41" cy="15" r="11" fill="${TONE.ochre}"/><path d="M4 52 V30 A22 22 0 0 1 26 52 Z" fill="${TONE.violet}"/><rect x="30" y="30" width="22" height="22" fill="${TONE.crimson}"/>`,
};

export const symbols = () => Object.entries(SYMBOLS).map(([id, shape]) => [`area-${id}.svg`, svg(76, 104, '', `<g transform="translate(0 4)">${shape}</g>`)]);
