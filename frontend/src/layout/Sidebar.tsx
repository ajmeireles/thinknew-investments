import type { Page } from "./types";

export function Sidebar({ page, navCollapsed, navigate }: { page: Page; navCollapsed: boolean; navigate: (page: Page) => void }) {
  return <aside className={`side ${navCollapsed ? "collapsed" : ""}`}>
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
    </aside>;
}
