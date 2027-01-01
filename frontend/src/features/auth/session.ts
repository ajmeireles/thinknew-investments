// Explicitly loopback-only: never send an access token to a configurable remote URL.
export function sessionApiEnabled(flag: string | undefined, origin: string): boolean {
  if (flag !== "true") return false;
  try {
    const url = new URL(origin);
    return ["http:", "https:"].includes(url.protocol)
      && ["localhost", "127.0.0.1"].includes(url.hostname);
  } catch {
    return false;
  }
}

export async function checkSession(getAccessToken: () => Promise<string>, subject: string, signal?: AbortSignal): Promise<string> {
  try {
    // One deadline protects token acquisition, fetch and response decoding.
    const deadline = AbortSignal.timeout(5000);
    const operationSignal = signal ? AbortSignal.any([signal, deadline]) : deadline;
    if (operationSignal.aborted) return "Session verification unavailable.";
    const token = await Promise.race([
      getAccessToken(),
      new Promise<never>((_, reject) => {
        if (operationSignal.aborted) {
          reject(operationSignal.reason);
          return;
        }
        operationSignal.addEventListener("abort", () => reject(operationSignal.reason), {once: true});
      }),
    ]);
    if (operationSignal.aborted || !token) return "Session verification unavailable.";
    const response = await fetch("/v1/session", {
      headers: { Authorization: `Bearer ${token}` },
      credentials: "omit", redirect: "error", cache: "no-store",
      signal: operationSignal,
    });
    if (response.status === 401) return "API rejected the session.";
    if (response.status === 403) return "No authorized tenant for this session.";
    if (!response.ok) return "Session verification unavailable.";
    const data: unknown = await response.json();
    if (data && typeof data === "object" && "subject" in data && data.subject === subject
        && "tenant_id" in data && typeof data.tenant_id === "string"
        && /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(data.tenant_id)) {
      return "API verified identity and synthetic tenant for this check.";
    }
    return "Session response not supported by this preview.";
  } catch {
    return "Session verification unavailable.";
  }
}

