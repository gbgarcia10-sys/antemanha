/* Contador anônimo de leitura — Cloudflare Pages Function.
   POST /api/progresso  {"ed":"pt","s":12}  → soma 1 ao capítulo 12 da edição em português
   POST /api/progresso  {"ed":"pt","s":"fim"} → soma 1 a "terminou o livro"
   GET  /api/progresso                       → todos os totais, em JSON
   Não guarda IP, nome, e-mail nem nada que identifique o leitor: só um número por capítulo.
   Precisa do armazenamento KV ligado ao projeto com o nome CONTADOR
   (Cloudflare → Workers & Pages → antemanha → Settings → Bindings → KV namespace). */

const EDICOES = new Set(['pt', 'en']);
const MAX_SECAO = 80;

function chaveValida(ed, s) {
  if (!EDICOES.has(ed)) return null;
  if (s === 'fim') return `${ed}:fim`;
  if (Number.isInteger(s) && s >= 0 && s <= MAX_SECAO) return `${ed}:${s}`;
  return null;
}

export async function onRequestPost({ request, env }) {
  if (!env.CONTADOR) return new Response(null, { status: 204 });
  let body;
  try {
    const txt = await request.text();
    if (txt.length > 200) return new Response(null, { status: 413 });
    body = JSON.parse(txt);
  } catch (e) {
    return new Response(null, { status: 400 });
  }
  const chave = chaveValida(body && body.ed, body && body.s);
  if (!chave) return new Response(null, { status: 400 });
  const atual = parseInt(await env.CONTADOR.get(chave), 10) || 0;
  await env.CONTADOR.put(chave, String(atual + 1));
  return new Response(null, { status: 204 });
}

export async function onRequestGet({ env }) {
  const headers = { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' };
  if (!env.CONTADOR) return new Response(JSON.stringify({ ativo: false, totais: {} }), { headers });
  const totais = {};
  let cursor;
  do {
    const lista = await env.CONTADOR.list({ cursor });
    for (const k of lista.keys) totais[k.name] = parseInt(await env.CONTADOR.get(k.name), 10) || 0;
    cursor = lista.list_complete ? null : lista.cursor;
  } while (cursor);
  return new Response(JSON.stringify({ ativo: true, totais }), { headers });
}
