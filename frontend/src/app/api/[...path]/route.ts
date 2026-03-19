/**
 * Transparent proxy to the FastAPI backend.
 * All browser requests to /api/* are forwarded to the internal Docker API service.
 * API_INTERNAL_URL is a server-only env var — never exposed to the browser.
 */

const INTERNAL_API = process.env.API_INTERNAL_URL ?? 'http://localhost:8080'

type RouteContext = { params: { path: string[] } }

async function proxy(request: Request, { params }: RouteContext): Promise<Response> {
  const { search } = new URL(request.url)
  const target = `${INTERNAL_API}/${params.path.join('/')}${search}`

  const init: RequestInit = { method: request.method }
  if (request.method !== 'GET' && request.method !== 'HEAD') {
    init.body = await request.text()
    const ct = request.headers.get('content-type')
    if (ct) init.headers = { 'content-type': ct }
  }

  const upstream = await fetch(target, init)

  const headers = new Headers()
  const ct = upstream.headers.get('content-type')
  if (ct) headers.set('content-type', ct)
  const cl = upstream.headers.get('content-length')
  if (cl) headers.set('content-length', cl)

  return new Response(upstream.body, { status: upstream.status, headers })
}

export const GET  = (req: Request, ctx: RouteContext) => proxy(req, ctx)
export const POST = (req: Request, ctx: RouteContext) => proxy(req, ctx)
