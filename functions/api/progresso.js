/* Contador anônimo de leitura — Cloudflare Pages Function.
   POST /api/progresso  {"ed":"pt","s":12}                    → +1 leitor no capítulo (seção 12)
   POST /api/progresso  {"ed":"pt","s":12,"p":[25,50]}       → +1 leitor que passou de 25% e de 50% das páginas do capítulo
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
const MARCOS = new Set([0, 25, 50, 75, 100]);   // 0 = abriu o capítulo (desde que a medição começou)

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

  if (b.p !== undefined) {                          // profundidade de leitura no capítulo
    const ps = Array.isArray(b.p) ? [...new Set(b.p)] : [];
    if (!secaoOk || !ps.length || ps.length > 5 || !ps.every(v => MARCOS.has(v))) return new Response(null, { status: 400 });
    for (const v of ps) await somar(env, `${b.ed}:${b.s}:p${v}`);
    return new Response(null, { status: 204 });
  }

  if (secaoOk) await somar(env, `${b.ed}:${b.s}`);
  else if (ESPECIAIS.has(b.s)) await somar(env, `${b.ed}:${b.s}`);
  else return new Response(null, { status: 400 });
  return new Response(null, { status: 204 });
}

// A leitura dos números saiu daqui: agora fica em /painel/dados (functions/painel/dados.js),
// que está protegido por login (Cloudflare Access). Este endereço só recebe contagens.
export async function onRequestGet() {
  return new Response(null, { status: 405, headers: { Allow: 'POST' } });
}
