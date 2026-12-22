// Texto como contorno vetorial. Dentro de <img> o GitHub não carrega fontes, e a
// fonte do sistema mudaria a largura e o desenho em cada dispositivo.

import { readFileSync } from 'node:fs';

const FONTS = JSON.parse(readFileSync(new URL('./glyphs.json', import.meta.url), 'utf8'));

function layout(content, style) {
  const { glyphs, kern } = FONTS[style];
  let x = 0;
  let previous = '';
  const placed = [];
  for (const char of content) {
    const glyph = glyphs[char];
    if (!glyph) throw new Error(`caractere fora da tabela de contornos: "${char}" em "${content}"`);
    x += kern[previous + char] ?? 0;
    placed.push({ x, path: glyph[1] });
    x += glyph[0];
    previous = char;
  }
  return { width: x, placed };
}

/** Largura exata, na mesma unidade de `size`. */
export function measure(content, size, style = 'text') {
  return (layout(content, style).width * size) / 1000;
}

const round = (n) => Math.round(n * 10) / 10;

/** Linha de texto com a base em (x, y). `anchor`: start, middle ou end. */
export function text(content, x, y, { size = 17, style = 'text', fill, anchor = 'start' } = {}) {
  const { width, placed } = layout(String(content), style);
  const scale = size / 1000;
  const left = x - width * scale * { start: 0, middle: 0.5, end: 1 }[anchor];
  const glyphs = placed
    .filter((glyph) => glyph.path)
    .map((glyph) => `<path transform="translate(${glyph.x})" d="${glyph.path}"/>`)
    .join('');
  return `<g fill="${fill}" transform="translate(${round(left)} ${round(y)}) scale(${scale})">${glyphs}</g>`;
}

/** Quebra um parágrafo em linhas que cabem em `width`. */
export function wrap(content, width, size, style = 'text') {
  const lines = [''];
  for (const word of content.split(' ')) {
    const candidate = lines.at(-1) ? `${lines.at(-1)} ${word}` : word;
    if (measure(candidate, size, style) <= width) lines[lines.length - 1] = candidate;
    else lines.push(word);
  }
  return lines;
}

const ESCAPES = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' };
const escape = (value) => String(value).replace(/[&<>"]/g, (char) => ESCAPES[char]);

/** Documento SVG com título acessível, já que o texto desenhado não é lido. */
export function svg(width, height, title, body, style = '') {
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="${escape(title)}">
<title>${escape(title)}</title>
${style ? `<style>${style}</style>\n` : ''}${body}
</svg>
`;
}
