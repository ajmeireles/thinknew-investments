// Runtime boundary for the public foundation capability contract.
type Capabilities = { mode: "foundation"; authenticated_data: false; private_data: false };

function isFoundationCapabilities(value: unknown): value is Capabilities {
  if (!value || typeof value !== "object") return false;
  return "mode" in value && value.mode === "foundation"
    && "authenticated_data" in value && value.authenticated_data === false
    && "private_data" in value && value.private_data === false;
}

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
    const data: unknown = await response.json();
    if (!isFoundationCapabilities(data)) {
      return "API contract not supported by this preview.";
    }
    return "API reachable — private data unavailable.";
  } catch {
    return "API unavailable — synthetic preview only.";
  }
}
