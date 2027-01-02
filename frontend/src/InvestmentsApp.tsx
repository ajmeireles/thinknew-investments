import { useState } from "react";
import { checkApi } from "./features/api/status";
import { Catalogue, instruments } from "./pages/Catalogue";
import { Overview } from "./pages/Overview";
import { Account, useAccount } from "./features/auth/Account";

import type { Page } from "./layout/types";
import { Sidebar } from "./layout/Sidebar";
import { DisplaySettings } from "./layout/DisplaySettings";
import { Header, type Palette, type Menu } from "./layout/Header";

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
  const [menu, setMenu] = useState<Menu>(null);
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
      <Header page={page} navCollapsed={navCollapsed} toggleNav={() => setNavCollapsed(value => !value)} theme={theme} toggleTheme={() => setTheme(value => value === "light" ? "dark" : "light")} palette={palette} selectPalette={item => { setPalette(item); setMenu(null); }} menu={menu} setMenu={setMenu} refreshing={refreshing} refresh={() => void refresh()} profile={{ email: account.email, status: account.status, pending: account.pending, open: menu === "profile", toggle: () => { setPage("account"); setMenu(menu === "profile" ? null : "profile"); }, navigate: () => navigate("account"), signOut: () => { setMenu(null); account.signOut?.(); } }} />
      {apiStatus && <div className="refresh-status" role="status">{apiStatus}</div>}
      <div className="content">{page === "account" && <Account />}{page !== "account" && <>{storageError && <p role="alert">Local storage unavailable; changes may not survive reload.</p>}{page === "catalogue" ? <Catalogue selected={selected} onToggle={toggle} /> : page === "holdings" ? <section className="panel allocation"><h1>Demo portfolio</h1><p>Selected instruments only. No actual holdings, quantities or valuations.</p><p aria-live="polite">{selected.length} selected</p>{!selected.length && <p>No instruments selected.</p>}{instruments.filter(x => selected.includes(x.isin)).map(x => <div className="allocation-row" key={x.isin}><span>{x.ticker} — {x.name}</span><button className="pill" onClick={() => toggle(x.isin)}>Remove {x.ticker}</button></div>)}<button className="button" onClick={() => navigate("catalogue")}>Browse instruments</button></section> : <Overview />}</>}</div>
      {menu === "settings" && <DisplaySettings density={density} setDensity={setDensity} close={() => setMenu(null)} reset={() => { setTheme("light"); setPalette("default"); setDensity("comfortable"); }} />}
    </main>
  </div>;
}

