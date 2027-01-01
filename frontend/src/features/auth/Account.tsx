import { useState } from "react";
import { AuthKitProvider, useAuth } from "@workos-inc/authkit-react";
import { appRedirectUri, parseClientId } from "./config";
import { checkSession, sessionApiEnabled } from "./session";

const clientId = parseClientId(import.meta.env.VITE_WORKOS_CLIENT_ID);
const redirectUri = appRedirectUri(window.location.origin, import.meta.env.BASE_URL);
const supportedMethods = new Set(["Password", "MagicAuth", "Passkey", "GoogleOAuth", "MicrosoftOAuth", "AppleOAuth"]);
const callback = new URLSearchParams(window.location.search);
export const returningFromAuth = callback.has("code") || callback.has("error");

export function Account() {
  const [expired, setExpired] = useState(false);
  if (!clientId) {
    return <section className="panel account-panel">
      <h1>Account access</h1>
      <p>Registration and sign-in are not configured in this preview.</p>
      <p>You can continue exploring the public catalogue and synthetic demo without an account.</p>
    </section>;
  }
  return <AuthKitProvider clientId={clientId} redirectUri={redirectUri} devMode={false}
    onRefreshFailure={() => setExpired(true)}>
    <AccountContent expired={expired}/>
  </AuthKitProvider>;
}

function AccountContent({ expired }: { expired: boolean }) {
  const { isLoading, user, impersonator, authenticationMethod, signIn, signUp, signOut, getAccessToken } = useAuth();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState(false);

  async function start(action: () => void | Promise<void>) {
    setPending(true);
    setError(false);
    try {
      await action();
    } catch {
      setError(true);
      setPending(false);
    }
  }

  return <section className="panel account-panel">
    <h1>Account access</h1>
    {isLoading ? <p role="status">Checking session…</p> : expired ? <>
      <p role="alert">Your session has expired. Reload to sign in again.</p>
      <button className="button" onClick={() => window.location.assign(redirectUri)}>Reload preview</button>
    </> : user ? <>
      {user.emailVerified && !impersonator && authenticationMethod && supportedMethods.has(authenticationMethod) ? <>
        <p role="status">Signed in as {user.email}</p>
        <p>This is a demo identity only. Private portfolios and financial data are not connected.</p>
        {sessionApiEnabled(import.meta.env.VITE_SESSION_API_ENABLED, window.location.origin) && !pending &&
          <SessionCheck key={user.id} subject={user.id} getAccessToken={getAccessToken}/>}
      </> : <p role="alert">This demo session is not a supported verified personal sign-in.</p>}
      <button className="pill" disabled={pending} onClick={() => void start(() => signOut({returnTo: redirectUri}))}>Sign out</button>
    </> : <>
      {returningFromAuth && <p role="alert">Sign-in did not complete. Please try again.</p>}
      <p>Use the secure WorkOS sign-in page to register or access your account.</p>
      <div className="account-actions">
        <button className="button" disabled={pending} onClick={() => void start(() => signUp())}>Create account</button>
        <button className="pill" disabled={pending} onClick={() => void start(() => signIn())}>Sign in</button>
      </div>
      <p className="sub">The configured sign-in methods are managed by WorkOS. No private financial data is available in this preview.</p>
    </>}
    {error && <p role="alert">Unable to complete the account action. Please reload and try again.</p>}
  </section>;
}

function SessionCheck({ subject, getAccessToken }: { subject: string; getAccessToken: () => Promise<string> }) {
  const [result, setResult] = useState("");
  const [checking, setChecking] = useState(false);
  async function check() {
    setChecking(true);
    setResult("");
    try {
      setResult(await checkSession(getAccessToken, subject));
    } finally {
      setChecking(false);
    }
  }
  return <div>
    <button className="pill" disabled={checking} onClick={() => void check()}>Check API session</button>
    <p role="status">{checking ? "Checking API session…" : result}</p>
  </div>;
}
