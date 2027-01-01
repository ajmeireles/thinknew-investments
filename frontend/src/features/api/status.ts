export async function checkApi(base: string | undefined): Promise<string> {
  if (!base) return "API not configured — synthetic preview only.";
  try {
    const url = new URL(base);
    if (url.protocol !== "https:" && !(url.protocol === "http:" && ["localhost", "127.0.0.1"].includes(url.hostname))) {
      return "API configuration invalid.";
    }
    if (url.username || url.password || url.pathname !== "/" || url.search || url.hash) {
      return "API configuration invalid.";
    }
    const response = await fetch(new URL("/v1/capabilities", url), {
      credentials: "omit", redirect: "error", cache: "no-store", signal: AbortSignal.timeout(5000),
    });
    if (!response.ok) throw new Error("HTTP failure");
    const data = await response.json();
    if (!data || typeof data !== "object" || data.mode !== "foundation" || data.authenticated_data !== false || data.private_data !== false) {
      return "API contract not supported by this preview.";
    }
    return "API reachable — private data unavailable.";
  } catch {
    return "API unavailable — synthetic preview only.";
  }
}
