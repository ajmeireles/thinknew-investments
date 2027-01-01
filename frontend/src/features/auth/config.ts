const defaultInstitutionalSite = "https://thinknew-financial-historical-layout-preview-20270101.fantasticroot65.chatgpt.site/";

export function parseClientId(value: unknown): string | null {
  return typeof value === "string" && /^client_[A-Za-z0-9]+$/.test(value) ? value : null;
}

export function appRedirectUri(origin: string, base: string): string {
  return new URL(base, origin).href;
}

export function institutionalSiteUrl(value: unknown): string {
  if (typeof value !== "string" || !value.trim()) return defaultInstitutionalSite;
  try {
    const url = new URL(value);
    return url.protocol === "https:" ? url.href : defaultInstitutionalSite;
  } catch {
    return defaultInstitutionalSite;
  }
}
