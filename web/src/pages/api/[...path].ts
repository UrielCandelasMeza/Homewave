import type { APIRoute } from 'astro';

const proxyHandler: APIRoute = async ({ request, params }) => {
  const backendUrl = new URL(request.url);
  backendUrl.port = '8000';
  backendUrl.hostname = 'localhost';
  backendUrl.protocol = 'http:';

  // Extract the path after /api/
  // The original URL is something like https://urielcandelas.com/api/songs/all
  // The 'params.path' will be 'songs/all'
  backendUrl.pathname = `/api/${params.path || ''}`;

  // Forward the headers, especially the cookie
  const headers = new Headers(request.headers);
  // Remove host header so fetch uses the new host
  headers.delete('host');

  try {
    const res = await fetch(backendUrl.toString(), {
      method: request.method,
      headers: headers,
      body: request.method !== 'GET' && request.method !== 'HEAD' ? await request.arrayBuffer() : undefined,
      redirect: 'manual'
    });

    // Create the response from the backend
    const responseHeaders = new Headers(res.headers);
    
    // Si el backend envía una cookie de sesión, asegurarnos de que el dominio no cause problemas
    // Al pasar por el proxy, la cookie se seteará correctamente para el dominio actual
    
    return new Response(res.body, {
      status: res.status,
      statusText: res.statusText,
      headers: responseHeaders
    });
  } catch (error) {
    console.error("Proxy error:", error);
    return new Response(JSON.stringify({ detail: "Backend API is unreachable" }), {
      status: 502,
      headers: { 'Content-Type': 'application/json' }
    });
  }
};

export const GET = proxyHandler;
export const POST = proxyHandler;
export const PUT = proxyHandler;
export const DELETE = proxyHandler;
export const ALL = proxyHandler;

