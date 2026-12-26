const TOKEN_KEY = "metermate-auth-token";
let unauthorizedHandler = null;

export function getAuthToken() {
  try { return localStorage.getItem(TOKEN_KEY) || ""; }
  catch { return ""; }
}

export function setAuthToken(token) {
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token);
    else localStorage.removeItem(TOKEN_KEY);
  } catch { /* Ignore storage errors when blocked. */ }
}

export function onUnauthorized(handler) {
  unauthorizedHandler = handler;
}

export async function api(path, options = {}) {
  const headers = new Headers(options.headers || {});
  if (options.body !== undefined) headers.set("Content-Type", "application/json");
  const token = getAuthToken();
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  let response;
  try {
    response = await fetch(`/api${path}`, {
      ...options,
      headers,
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
    });
  } catch {
    throw new Error("MeterMate could not reach its billing server. Check the service and try again.");
  }

  const contentType = response.headers.get("content-type") || "";
  const payload = response.status === 204 ? { ok: true } : contentType.includes("application/json") ? await response.json() : null;
  if (!response.ok) {
    if (response.status === 401 && !path.startsWith("/auth/")) {
      setAuthToken("");
      unauthorizedHandler?.();
    }
    const detail = payload?.detail;
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg || "Invalid data").join("; ")
      : typeof detail === "string"
        ? detail
        : `Request failed (${response.status}).`;
    throw new Error(message);
  }
  return payload;
}
