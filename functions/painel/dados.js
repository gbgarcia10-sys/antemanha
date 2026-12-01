// Números do painel. Protegido junto com /painel pelo Cloudflare Access (login por e-mail).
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
