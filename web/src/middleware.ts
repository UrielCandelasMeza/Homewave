import { defineMiddleware } from "astro:middleware";

/** Routes that do NOT require authentication */
const PUBLIC_ROUTES = ["/login", "/register"];

export const onRequest = defineMiddleware(async (context, next) => {
  const { pathname } = context.url;

  // Allow public routes and static assets through immediately
  if (
    PUBLIC_ROUTES.includes(pathname) ||
    pathname.startsWith("/_astro") ||
    pathname.startsWith("/favicon") ||
    pathname.startsWith("/api/")
  ) {
    return next();
  }

  // Forward the browser's cookie to the API for session verification
  const cookieHeader = context.request.headers.get("cookie") ?? "";

  try {
    const res = await fetch("http://localhost:8000/api/auth/verify", {
      headers: { cookie: cookieHeader },
    });

    if (!res.ok) {
      return context.redirect("/login");
    }

    // Attach the verified user to locals so layouts/pages can read it
    const data = await res.json();
    context.locals.user = data.user;
    context.locals.cookieHeader = cookieHeader;
  } catch {
    // API unreachable — redirect to login
    return context.redirect("/login");
  }

  return next();
});
