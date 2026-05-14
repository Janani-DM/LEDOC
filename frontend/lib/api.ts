const base = () => process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") ?? "";

/** Builds an absolute URL to the FastAPI backend. */
export function apiUrl(path: string) {
  if (!base()) {
    throw new Error("NEXT_PUBLIC_API_URL is not set");
  }
  return `${base()}${path.startsWith("/") ? path : `/${path}`}`;
}

/** GET `/health` — connectivity check (no auth required). */
export async function fetchHealth(init?: RequestInit) {
  return fetch(apiUrl("/health"), { ...init, cache: "no-store" });
}

/** Fetch with optional Bearer token (e.g. JWT from your auth layer). */
export async function authorizedFetch(
  token: string | null,
  path: string,
  init: RequestInit = {},
) {
  const headers = new Headers(init.headers ?? {});
  if (token) headers.set("Authorization", `Bearer ${token}`);
  return fetch(apiUrl(path), { ...init, headers });
}
