export function parseClientId(value: unknown): string | null {
  return typeof value === "string" && /^client_[A-Za-z0-9]+$/.test(value) ? value : null;
}

export function appRedirectUri(origin: string, base: string): string {
  return new URL(base, origin).href;
}
