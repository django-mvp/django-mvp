/*
 * Gives every htmx request that changes something the page's CSRF token.
 *
 * Django refuses a POST, PUT, PATCH or DELETE without the token, and an htmx
 * request from a button outside a form sends none unless the page sets it. The
 * token comes from the <meta name="csrf-token"> mvp/base.html renders, which
 * works with CSRF_COOKIE_HTTPONLY and under a Content-Security-Policy, unlike an
 * inline hx-headers attribute. It goes only to this site: another origin never
 * receives it. A request that already names the header keeps its own.
 */

const HEADER = "X-CSRFToken";

const token = () => document.querySelector('meta[name="csrf-token"]')?.content ?? "";

function sameOrigin(path) {
  try {
    return new URL(path, location.href).origin === location.origin;
  } catch {
    return false;
  }
}

/** Starts adding the token to htmx requests. Call it once, when the script loads. */
export function startCsrf() {
  document.addEventListener("htmx:configRequest", (event) => {
    const { verb, path, headers } = event.detail;
    const named = Object.keys(headers).some((name) => name.toLowerCase() === "x-csrftoken");
    if (verb === "get" || named || !sameOrigin(path)) return;
    const value = token();
    if (value) headers[HEADER] = value;
  });
}
