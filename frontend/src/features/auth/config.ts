const defaultInstitutionalSite = "https://ajmeireles.github.io/thinknew-investments/";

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
    return url.href === defaultInstitutionalSite && !url.username && !url.password ? url.href : defaultInstitutionalSite;
  } catch {
    return defaultInstitutionalSite;
  }
}
