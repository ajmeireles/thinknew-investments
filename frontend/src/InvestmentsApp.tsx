import { useState } from "react";
import { checkApi } from "./features/api/status";
import { Catalogue, instruments } from "./pages/Catalogue";
import { Overview } from "./pages/Overview";
import { Account, useAccount } from "./features/auth/Account";

import type { Page } from "./layout/types";
import { Sidebar } from "./layout/Sidebar";
import { DisplaySettings } from "./layout/DisplaySettings";
type Palette = "default" | "soft" | "bw" | "nano" | "radiant" | "house" | "chiptune";

const paletteNames: Record<Palette, string> = {
  default: "Default", soft: "Soft", bw: "B&W", nano: "Nano", radiant: "Radiant", house: "House", chiptune: "Chiptune"
};

export function InvestmentsApp() {
  const account = useAccount();
  const [page, setPage] = useState<Page>("overview");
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
    <Sidebar page={page} navCollapsed={navCollapsed} navigate={navigate} />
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
      {menu === "settings" && <DisplaySettings density={density} setDensity={setDensity} close={() => setMenu(null)} reset={() => { setTheme("light"); setPalette("default"); setDensity("comfortable"); }} />}
    </main>
  </div>;
}

