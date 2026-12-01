/* Conta downloads dos arquivos em /baixar/ (PDF e ePub de cada edição) e entrega o arquivo normalmente.
   Só soma 1 por download completo: ignora pedidos parciais que não começam do início
   (o leitor de PDF do navegador costuma baixar o arquivo em pedaços).
   Nada pessoal é guardado: só o total por arquivo, no KV ligado como CONTADOR. */

async function somar(env, chave) {
  const atual = parseInt(await env.CONTADOR.get(chave), 10) || 0;
  await env.CONTADOR.put(chave, String(atual + 1));
}

export async function onRequest(context) {
  const { request, env, params } = context;
  const res = await env.ASSETS.fetch(request);
  try {
    if (env.CONTADOR && request.method === 'GET' && res.ok) {
      const range = request.headers.get('Range');
      if (!range || /^bytes=0-/.test(range)) {
        const nome = [].concat(params.path || []).join('/');
        const m = nome.match(/^antemanha-(pt|en)\.(pdf|epub)$/);
        if (m) context.waitUntil(somar(env, `${m[1]}:dl-${m[2]}`));
      }
    }
  } catch (e) { /* contar nunca pode impedir o download */ }
  return res;
}
