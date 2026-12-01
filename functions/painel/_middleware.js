// Senha do painel (/painel e /painel/dados).
// A senha NÃO fica no código: ela é a variável secreta PAINEL_SENHA, definida nas configurações
// do projeto na Cloudflare (Workers & Pages → antemanha → Settings → Variables and Secrets).
// Enquanto PAINEL_SENHA não existir, o painel continua aberto.
// Bloqueio: depois de 5 senhas erradas do mesmo endereço, espera 15 minutos.

const LIMITE = 5;
const BLOQUEIO_S = 15 * 60;

async function resumo(texto) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(texto));
  return new Uint8Array(b);
}
function iguais(a, b) {            // comparação em tempo constante
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a[i] ^ b[i];
  return d === 0;
}
function pedirSenha(msg = 'Senha necessária.') {
  return new Response(msg, {
    status: 401,
    headers: {
      'WWW-Authenticate': 'Basic realm="Painel Antemanha", charset="UTF-8"',
      'Cache-Control': 'no-store',
      'Content-Type': 'text/plain; charset=utf-8',
    },
  });
}

export async function onRequest({ request, env, next }) {
  const senha = env.PAINEL_SENHA;
  if (!senha) return next();

  const ip = request.headers.get('CF-Connecting-IP') || 'desconhecido';
  const chave = `auth-falhas:${ip}`;
  const kv = env.CONTADOR;
  const falhas = kv ? parseInt((await kv.get(chave)) || '0', 10) : 0;
  if (falhas >= LIMITE) {
    return new Response('Muitas tentativas erradas. Tente de novo em 15 minutos.', {
      status: 429,
      headers: { 'Retry-After': String(BLOQUEIO_S), 'Content-Type': 'text/plain; charset=utf-8' },
    });
  }

  const auth = request.headers.get('Authorization') || '';
  if (!auth.startsWith('Basic ')) return pedirSenha();
  let digitada = '';
  try {
    const dec = new TextDecoder().decode(Uint8Array.from(atob(auth.slice(6)), c => c.charCodeAt(0)));
    digitada = dec.slice(dec.indexOf(':') + 1);          // o nome de usuário pode ser qualquer um
  } catch (e) { return pedirSenha(); }

  if (iguais(await resumo(digitada), await resumo(senha))) {
    const resp = await next();
    const r = new Response(resp.body, resp);
    r.headers.set('Cache-Control', 'no-store');
    return r;
  }
  if (kv) await kv.put(chave, String(falhas + 1), { expirationTtl: BLOQUEIO_S });
  return pedirSenha('Senha errada.');
}
