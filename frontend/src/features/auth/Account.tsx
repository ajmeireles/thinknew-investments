import { redirectUri, returningFromAuth, useAccount } from "./AccountSession";
export { AccountProvider, returningFromAuth, useAccount } from "./AccountSession";

export function Account() {
  const account = useAccount();
  return <section className="panel account-panel">
    <h1>Account access</h1>
    {account.status === "unconfigured" ? <>
      <p>Registration and sign-in are not configured in this preview.</p>
      <p>You can continue exploring the public catalogue and synthetic demo without an account.</p>
    </> : account.error ? <>
      <p role="alert">Unable to complete the account action. Please reload and try again.</p>
      <button className="button" onClick={() => window.location.assign(redirectUri)}>Reload preview</button>
    </> : account.status === "loading" ? <p role="status">Checking session…</p> : account.status === "expired" ? <>
      <p role="alert">Your session has expired. Reload to sign in again.</p>
      <button className="button" onClick={() => window.location.assign(redirectUri)}>Reload preview</button>
    </> : account.status === "authenticated" || account.status === "unsupported" ? <>
      {account.status === "authenticated" ? <>
        <p role="status">Signed in as {account.email}</p>
        <p>This is a demo identity only. Private portfolios and financial data are not connected.</p>
        {account.apiResult ? <div>
          <p role="status">{account.apiResult}</p>
          <button className="pill" disabled={account.apiResult === "Checking API session…"}
            onClick={account.retry}>Retry API session check</button>
        </div> : <p>API session verification is not enabled in this preview.</p>}
      </> : <p role="alert">This demo session is not a supported verified personal sign-in.</p>}
      <button className="pill" disabled={account.pending} onClick={account.signOut}>Sign out</button>
    </> : <>
      {returningFromAuth && <p role="alert">Sign-in did not complete. Please try again.</p>}
      <p>Use the secure WorkOS sign-in page to register or access your account.</p>
      <div className="account-actions">
        <button className="button" disabled={account.pending} onClick={account.signUp}>Create account</button>
        <button className="pill" disabled={account.pending} onClick={account.signIn}>Sign in</button>
      </div>
      <p className="sub">The configured sign-in methods are managed by WorkOS. No private financial data is available in this preview.</p>
    </>}
  </section>;
}
