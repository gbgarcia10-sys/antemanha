/* Contador anônimo de leitura — Cloudflare Pages Function.
   POST /api/progresso  {"ed":"pt","s":12}                    → +1 leitor no capítulo (seção 12)
   POST /api/progresso  {"ed":"pt","s":"fim"}                 → +1 terminou o livro
   POST /api/progresso  {"ed":"pt","s":"chegada-trecho"}      → +1 visita vinda de um trecho compartilhado (também chegada-tiktok, -reels, -instagram, -youtube, -wattpad, -whatsapp, -x)
   POST /api/progresso  {"ed":"pt","s":12,"tipo":"share"|"copy"|"mark","txt":"..."} → +1 no trecho compartilhado/copiado/destacado
   GET  /api/progresso                                        → totais e trechos, em JSON
   Não guarda IP, nome, e-mail nem nada que identifique o leitor. Dos trechos, guarda só o texto do livro.
   Precisa do KV ligado ao projeto com o nome CONTADOR. */

const EDICOES = new Set(['pt', 'en']);
const MAX_SECAO = 80;
const ORIGENS = ['trecho', 'tiktok', 'reels', 'instagram', 'youtube', 'wattpad', 'whatsapp', 'x'];
const ESPECIAIS = new Set(['fim', ...ORIGENS.map(o => 'chegada-' + o)]);
const TIPOS = new Set(['share', 'copy', 'mark']);

function hash(txt) {
  let h = 5381;
  for (let i = 0; i < txt.length; i++) h = ((h << 5) + h + txt.charCodeAt(i)) | 0;
  return (h >>> 0).toString(36);
}
const limpa = t => String(t).replace(/\s+/g, ' ').trim().slice(0, 300);

async function somar(env, chave) {
  const atual = parseInt(await env.CONTADOR.get(chave), 10) || 0;
  await env.CONTADOR.put(chave, String(atual + 1));
}

export async function onRequestPost({ request, env }) {
  if (!env.CONTADOR) return new Response(null, { status: 204 });
  let b;
  try {
    const txt = await request.text();
    if (txt.length > 2000) return new Response(null, { status: 413 });
    b = JSON.parse(txt);
  } catch (e) {
    return new Response(null, { status: 400 });
  }
  if (!b || !EDICOES.has(b.ed)) return new Response(null, { status: 400 });
  const secaoOk = Number.isInteger(b.s) && b.s >= 0 && b.s <= MAX_SECAO;

  if (b.tipo !== undefined) {                       // trecho compartilhado ou copiado
    const t = limpa(b.txt || '');
    if (!TIPOS.has(b.tipo) || !secaoOk || t.length < 3) return new Response(null, { status: 400 });
    const chave = `${b.ed}:trecho:${b.s}:${hash(t)}`;
    let reg = null;
    try { reg = JSON.parse(await env.CONTADOR.get(chave)); } catch (e) {}
    reg = reg && typeof reg === 'object' ? reg : { t, share: 0, copy: 0, mark: 0 };
    reg[b.tipo] = (reg[b.tipo] || 0) + 1;
    await env.CONTADOR.put(chave, JSON.stringify(reg));
    return new Response(null, { status: 204 });
  }

  if (secaoOk) await somar(env, `${b.ed}:${b.s}`);
  else if (ESPECIAIS.has(b.s)) await somar(env, `${b.ed}:${b.s}`);
  else return new Response(null, { status: 400 });
  return new Response(null, { status: 204 });
}

export async function onRequestGet({ env }) {
  const headers = { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' };
  if (!env.CONTADOR) return new Response(JSON.stringify({ ativo: false, totais: {}, trechos: [] }), { headers });
  const totais = {}, trechos = [];
  let cursor;
  do {
    const lista = await env.CONTADOR.list({ cursor });
    for (const k of lista.keys) {
      const v = await env.CONTADOR.get(k.name);
      const m = k.name.match(/^(pt|en):trecho:(\d+):/);
      if (m) {
        try { const r = JSON.parse(v); trechos.push({ ed: m[1], s: +m[2], t: r.t, share: r.share || 0, copy: r.copy || 0, mark: r.mark || 0 }); } catch (e) {}
      } else {
        totais[k.name] = parseInt(v, 10) || 0;
      }
    }
    cursor = lista.list_complete ? null : lista.cursor;
  } while (cursor);
  trechos.sort((a, b) => (b.share + b.copy) - (a.share + a.copy));
  return new Response(JSON.stringify({ ativo: true, totais, trechos }), { headers });
}
