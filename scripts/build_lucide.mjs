// scripts/build_lucide.mjs
// Lucide icons are ISC licensed; only this small subset is shipped as a static sprite.
import { readFileSync, writeFileSync } from 'node:fs';
const names = ['layout-dashboard','library','arrow-left-right','search','chart-no-axes-combined','shield-check','activity','circle-help','panel-left-close','panel-left-open','bell','refresh-cw','command','arrow-up-right','calendar-days','rows-3','clock-3','circle-check','triangle-alert','info','database','chevron-right','x'];
const symbols = names.map(name => {
  const svg = readFileSync(`node_modules/lucide-static/icons/${name}.svg`, 'utf8');
  const content = svg.match(/<svg\b[^>]*>([\s\S]*?)<\/svg>/)?.[1];
  if (!content) throw new Error(`Invalid Lucide icon: ${name}`);
  return `<symbol id="${name}" viewBox="0 0 24 24">${content}</symbol>`;
}).join('\n');
writeFileSync('dashboard/lucide.svg', `<!-- dashboard/lucide.svg; generated from lucide-static (ISC) -->\n<svg xmlns="http://www.w3.org/2000/svg" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">\n${symbols}\n</svg>\n`);
writeFileSync('dashboard/LUCIDE-LICENSE.txt', '# dashboard/LUCIDE-LICENSE.txt\n' + readFileSync('node_modules/lucide-static/LICENSE', 'utf8'));
