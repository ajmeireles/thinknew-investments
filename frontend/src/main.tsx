import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";
import { checkApi } from "./features/api/status";
import { Catalogue, instruments } from "./pages/Catalogue";
import { Overview } from "./pages/Overview";
import { Account, AccountProvider, returningFromAuth, useAccount } from "./features/auth/Account";
import { InstitutionalHome } from "./pages/InstitutionalHome";
import { LoginPage } from "./pages/LoginPage";

type Page = "overview" | "catalogue" | "holdings" | "account";
type Palette = "default" | "soft" | "bw" | "nano" | "radiant" | "house" | "chiptune";

const paletteNames: Record<Palette, string> = {
  default: "Default", soft: "Soft", bw: "B&W", nano: "Nano", radiant: "Radiant", house: "House", chiptune: "Chiptune"
};

function InvestmentsApp() {
  const account = useAccount();
  const [page, setPage] = useState<Page>(returningFromAuth ? "account" : "overview");
  const [selected, setSelected] = useState<string[]>(() => {
    try { const value: unknown = JSON.parse(localStorage.getItem("thinknew-demo-selection-v1") ?? "[]"); return Array.isArray(value) ? instruments.filter(x => value.includes(x.isin)).map(x => x.isin) : []; } catch { return []; }
  });
  const [storageError, setStorageError] = useState(false);
  const [navCollapsed, setNavCollapsed] = useState(false);
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const [palette, setPalette] = useState<Palette>("default");
  const [menu, setMenu] = useState<"language" | "palette" | "profile" | "settings" | null>(null);
  const [apiStatus, setApiStatus] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);
  const [density, setDensity] = useState<"comfortable" | "compact">("comfortable");

  function navigate(next: Page) { setPage(next); setMenu(null); }
  function toggle(isin: string) {
    const next = selected.includes(isin) ? selected.filter(x => x !== isin) : [...selected, isin];
    setSelected(next);
    try { localStorage.setItem("thinknew-demo-selection-v1", JSON.stringify(next)); setStorageError(false); } catch { setStorageError(true); }
  }
  async function refresh() {
    setRefreshing(true); setMenu(null); setApiStatus("Checking API…");
    try { setApiStatus(await checkApi(import.meta.env.VITE_API_BASE_URL)); }
    finally { setRefreshing(false); }
  }

  // data-auth-status is a test observability signal only. Never use it for security or authorization decisions.
  return <div className={`shell theme-${theme} palette-${palette} density-${density}`} data-auth-status={account.status}>
    <aside className={`side ${navCollapsed ? "collapsed" : ""}`}>
      <div className="logo"><img className="logo-mark" src={`${import.meta.env.BASE_URL}tni_insignia.svg`} alt="" /><span>ThinkNew Financial</span></div>
      <div className="nav-title">Portfolio</div>
      <nav className="nav">
        <a className={page === "overview" ? "active" : ""} aria-label="Overview" href="#overview" onClick={e => { e.preventDefault(); navigate("overview"); }} aria-current={page === "overview" ? "page" : undefined}><span className="icon">⌂</span><span>Overview</span></a>
        <a href="#holdings" aria-label="Demo portfolio" aria-current={page === "holdings" ? "page" : undefined} className={page === "holdings" ? "active" : ""} onClick={e => { e.preventDefault(); navigate("holdings"); }}><span className="icon">▦</span><span>Demo portfolio</span></a>
        <a href="#" aria-disabled="true" tabIndex={-1} onClick={e => e.preventDefault()}><span className="icon">↔</span><span>Transactions</span></a>
        <a href="#" aria-disabled="true" tabIndex={-1} onClick={e => e.preventDefault()}><span className="icon">◈</span><span>Dividends & interest</span></a>
        <a href="#" aria-disabled="true" tabIndex={-1} onClick={e => e.preventDefault()}><span className="icon">◒</span><span>Performance</span></a>
      </nav>
      <div className="nav-title">Research</div><nav className="nav"><a aria-label="Instruments" href="#catalogue" className={page === "catalogue" ? "active" : ""} aria-current={page === "catalogue" ? "page" : undefined} onClick={e => { e.preventDefault(); navigate("catalogue"); }}><span className="icon">▤</span><span>Instruments</span></a></nav>
      <div className="nav-title">Workspace</div><nav className="nav"><a href="#" aria-disabled="true" tabIndex={-1} onClick={e => e.preventDefault()}><span className="icon">⇧</span><span>Import</span></a><a href="#" aria-disabled="true" tabIndex={-1} onClick={e => e.preventDefault()}><span className="icon">↗</span><span>Export</span></a><a href="#" aria-disabled="true" tabIndex={-1} onClick={e => e.preventDefault()}><span className="icon">⚙</span><span>Settings</span></a></nav>
      <div className="side-foot">Prototype · synthetic data</div>
    </aside>
    <main className="main">
      <header className="top">
        <div className="top-left"><button className="icon-button menu-button" aria-label={navCollapsed ? "Open menu" : "Close menu"} onClick={() => setNavCollapsed(value => !value)}>{navCollapsed ? "☰" : "☰"}</button><div className="brand-title">ThinkNew Financial</div><div className="crumb">{page === "overview" ? "Portfolio / Overview" : page === "holdings" ? "Portfolio / Demo portfolio" : page === "account" ? "Workspace / Account" : "Research / Instruments"}</div></div>
        <div className="top-right">
          <button className="top-control" aria-label="Language" disabled title="Translations not implemented">English</button>
          <div className="menu-anchor"><button className="icon-button" aria-label="Change theme" aria-haspopup="menu" aria-expanded={menu === "palette"} onClick={() => setMenu(menu === "palette" ? null : "palette")}>◉</button>{menu === "palette" && <div className="top-menu palette-menu" role="menu">{(Object.keys(paletteNames) as Palette[]).map(item => <button role="menuitem" key={item} className={item === palette ? "selected" : ""} onClick={() => { setPalette(item); setMenu(null); }}>{paletteNames[item]}</button>)}</div>}</div>
          <button className="icon-button" aria-label={theme === "light" ? "Toggle dark mode" : "Toggle light mode"} onClick={() => setTheme(value => value === "light" ? "dark" : "light")}>{theme === "light" ? "☾" : "☀"}</button>
          <button className="icon-button" aria-label="Settings" onClick={() => setMenu(menu === "settings" ? null : "settings")}>⚙</button>
          <button className="icon-button" aria-label="Refresh" disabled={refreshing} onClick={() => void refresh()}>↻</button>
          <div className="menu-anchor"><button className="profile-button" aria-label="Account" aria-haspopup="menu" aria-expanded={menu === "profile"} onClick={() => { setPage("account"); setMenu(menu === "profile" ? null : "profile"); }}><span className="avatar" aria-hidden="true">{account.email ? account.email[0].toUpperCase() : "◎"}</span><span className="profile-identity" title={account.email}>{account.email ?? "Account"}</span>⌄</button>{menu === "profile" && <div className="top-menu profile-menu" role="menu"><div className="profile-summary"><strong>{account.email ?? "Account"}</strong><small>{account.status === "authenticated" ? "Signed in · demo identity" : account.status === "loading" ? "Checking session…" : account.status === "expired" ? "Session expired" : "Not signed in"}</small></div><button role="menuitem" onClick={() => navigate("account")}>Account access</button>{(account.status === "authenticated" || account.status === "unsupported") && <button role="menuitem" disabled={account.pending} onClick={() => {setMenu(null); account.signOut?.();}}>Sign out</button>}</div>}</div>
        </div>
      </header>
      {apiStatus && <div className="refresh-status" role="status">{apiStatus}</div>}
      <div className="content">{page === "account" && <Account />}{page !== "account" && <>{storageError && <p role="alert">Local storage unavailable; changes may not survive reload.</p>}{page === "catalogue" ? <Catalogue selected={selected} onToggle={toggle} /> : page === "holdings" ? <section className="panel allocation"><h1>Demo portfolio</h1><p>Selected instruments only. No actual holdings, quantities or valuations.</p><p aria-live="polite">{selected.length} selected</p>{!selected.length && <p>No instruments selected.</p>}{instruments.filter(x => selected.includes(x.isin)).map(x => <div className="allocation-row" key={x.isin}><span>{x.ticker} — {x.name}</span><button className="pill" onClick={() => toggle(x.isin)}>Remove {x.ticker}</button></div>)}<button className="button" onClick={() => navigate("catalogue")}>Browse instruments</button></section> : <Overview />}</>}</div>
      {menu === "settings" && <div className="settings-drawer" role="dialog" aria-label="Display settings"><div className="drawer-head"><h2>Display settings</h2><button className="icon-button" aria-label="Close settings" onClick={() => setMenu(null)}>×</button></div><p>Personalize this browser-only preview.</p><label>Density<select value={density} onChange={e => setDensity(e.target.value as "comfortable" | "compact")}><option value="comfortable">Comfortable</option><option value="compact">Compact</option></select></label><div className="drawer-actions"><button className="button" onClick={() => { setTheme("light"); setPalette("default"); setDensity("comfortable"); }}>Reset appearance</button><button className="pill" onClick={() => setMenu(null)}>Done</button></div></div>}
    </main>
  </div>;
}

type Route = "institutional" | "login" | "app";

function routeFromHash(): Route {
  if (window.location.hash === "#/login") return "login";
  if (window.location.hash === "#/app") return "app";
  return "institutional";
}

function App() {
  const account = useAccount();
  const [route, setRoute] = useState<Route>(() => returningFromAuth ? "app" : routeFromHash());

  useEffect(() => {
    const onHashChange = () => setRoute(routeFromHash());
    window.addEventListener("hashchange", onHashChange);
    return () => window.removeEventListener("hashchange", onHashChange);
  }, []);

  if (route === "institutional") return <InstitutionalHome />;
  if (route === "login") return <LoginPage />;
  if (account.status !== "authenticated" && account.status !== "unconfigured") return <LoginPage />;
  return <InvestmentsApp />;
}

createRoot(document.getElementById("root")!).render(<AccountProvider><App /></AccountProvider>);

