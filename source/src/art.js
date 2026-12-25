// Рисунки игр: векторные строки превращаются в картинки по запросу
import T from './art_table.json'; import K from './art_cake.json'; import B from './art_beach.json';
const A = { ...T.art, ...K.art, ...B.art }, U = {};
// рука собирается из ладони, рукава, манжеты и закуски; «s» на конце имени даёт её чёрную тень
const hand = n => { const [, i, p, s] = /^h(\d+)([oabc])(s?)$/.exec(n), H = T.hands; let v = H.h[i + p]; for (const k in H.i) v = v.split('@' + k).join(H.i[k]); v = v.split('@s').join(H.s[i][0]).split('@c').join(H.s[i][1]); if (s) v = v.replace(/(fill|stroke)="#[0-9a-fA-F]+"/g, '$1="#000"').replace(/ opacity="[^"]+"/g, ''); return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 375" width="1100" height="375"><g stroke-linejoin="round" stroke-linecap="round">${v}</g></svg>`; };
export const url = n => U[n] ||= URL.createObjectURL(new Blob([A[n] || hand(n)], { type: 'image/svg+xml' }));
export const im = (n, css = '', cls = '') => `<img class="${cls}" src="${url(n)}" alt="" draggable="false" style="${css}">`;
export const warmArt = (...ns) => Promise.all(ns.flat().map(n => { const i = new Image(); i.src = url(n); return i.decode().catch(() => { }); }));
