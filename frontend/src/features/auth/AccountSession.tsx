import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { AuthKitProvider, useAuth } from "@workos-inc/authkit-react";
import { appRedirectUri, institutionalSiteUrl, parseClientId } from "./config";
import { checkSession, sessionApiEnabled } from "./session";

const clientId = parseClientId(import.meta.env.VITE_WORKOS_CLIENT_ID);
export const redirectUri = appRedirectUri(window.location.origin, import.meta.env.BASE_URL);
const appRoot = appRedirectUri(window.location.origin, import.meta.env.BASE_URL);
const logoutReturnTo = institutionalSiteUrl(import.meta.env.VITE_INSTITUTIONAL_SITE_URL || appRoot);
const apiEnabled = sessionApiEnabled(import.meta.env.VITE_SESSION_API_ENABLED, window.location.origin);
const supportedMethods = new Set(["Password", "MagicAuth", "Passkey", "GoogleOAuth", "MicrosoftOAuth", "AppleOAuth"]);
const callback = new URLSearchParams(window.location.search);
export const returningFromAuth = callback.has("code") || callback.has("error");

type AccountState = {
  status: "unconfigured" | "loading" | "expired" | "anonymous" | "unsupported" | "authenticated";
  email?: string;
  apiResult?: string;
  pending: boolean;
  error: boolean;
  signIn?: () => void;
  signUp?: () => void;
  signOut?: () => void;
  retry?: () => void;
};
const AccountContext = createContext<AccountState>({status: "unconfigured", pending: false, error: false});
export const useAccount = () => useContext(AccountContext);

export function AccountProvider({ children }: { children: ReactNode }) {
  const [expired, setExpired] = useState(false);
  if (!clientId) return <>{children}</>;
  return <AuthKitProvider clientId={clientId} redirectUri={redirectUri} devMode={false}
    onRefreshFailure={() => setExpired(true)}>
    <AccountSession expired={expired}>{children}</AccountSession>
  </AuthKitProvider>;
}

function AccountSession({ children, expired }: { children: ReactNode; expired: boolean }) {
  const { isLoading, user, impersonator, authenticationMethod, signIn, signUp, signOut, getAccessToken } = useAuth();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState(false);
  const [signingOut, setSigningOut] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const [verification, setVerification] = useState<{subject: string; attempt: number; result: string}>();
  const verified = !!(user?.emailVerified && !impersonator && authenticationMethod && supportedMethods.has(authenticationMethod));
  const subject = !expired && !isLoading && !signingOut && verified ? user?.id : undefined;

  useEffect(() => {
    if (!subject || !apiEnabled) {
      setVerification(undefined);
      return;
    }
    const controller = new AbortController();
    void checkSession(getAccessToken, subject, controller.signal).then(result => {
      if (!controller.signal.aborted) setVerification({subject, attempt, result});
    });
    return () => controller.abort();
  }, [subject, attempt, getAccessToken]);

  async function start(action: () => void | Promise<void>, logout = false) {
    setPending(true);
    setError(false);
    if (logout) {
      setSigningOut(true);
      setVerification(undefined);
    }
    try {
      await action();
    } catch {
      setError(true);
      setPending(false);
      // Do not restore an apparently authorized identity after a failed logout.
    }
  }

  const status = expired ? "expired" : isLoading || signingOut ? "loading" : !user ? "anonymous"
    : verified ? "authenticated" : "unsupported";
  const apiResult = subject && apiEnabled
    ? verification?.subject === subject && verification.attempt === attempt
      ? verification.result : "Checking API session…"
    : undefined;

  return <AccountContext.Provider value={{
    status, email: status === "authenticated" ? user?.email : undefined,
    pending, error, apiResult,
    signIn: () => void start(() => signIn()),
    signUp: () => void start(() => signUp()),
    signOut: () => void start(() => signOut({returnTo: logoutReturnTo}), true),
    retry: apiEnabled && subject ? () => setAttempt(value => value + 1) : undefined,
  }}>{children}</AccountContext.Provider>;
}

