// Vercel Edge Middleware: simple HTTP Basic auth (test/test).
// Protects every route. Static assets are served only after auth.
export const config = {
  matcher: ['/((?!_next/static|favicon.ico).*)'],
};

const USER = 'test';
const PASS = 'test';

export default function middleware(req) {
  const auth = req.headers.get('authorization') || '';
  if (auth.startsWith('Basic ')) {
    try {
      const decoded = atob(auth.slice(6));
      const idx = decoded.indexOf(':');
      const u = decoded.slice(0, idx);
      const p = decoded.slice(idx + 1);
      if (u === USER && p === PASS) {
        return; // pass through
      }
    } catch (_) {
      // fall through to challenge
    }
  }
  return new Response('Authentication required', {
    status: 401,
    headers: {
      'WWW-Authenticate': 'Basic realm="uchuu-haiku", charset="UTF-8"',
      'Content-Type': 'text/plain; charset=utf-8',
    },
  });
}
