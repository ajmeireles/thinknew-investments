import { useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";
import { Catalogue } from "./pages/Catalogue";
import { Overview } from "./pages/Overview";
function App(){
const [page,setPage]=useState<"overview"|"catalogue">("overview");
return (
<div className="shell">
<aside className="side"><div className="logo"><div className="logo-mark">TN</div><span>ThinkNew</span></div><div className="nav-title">Portfolio</div><nav className="nav"><a className={page==="overview"?"active":""} aria-label="Overview" href="#overview" onClick={e=>{e.preventDefault();setPage("overview")}} aria-current={page==="overview"?"page":undefined}><span className="icon">⌂</span><span>Overview</span></a><a href="#" aria-disabled="true" tabIndex={-1} onClick={e=>e.preventDefault()}><span className="icon">▦</span><span>Holdings</span></a><a href="#" aria-disabled="true" tabIndex={-1} onClick={e=>e.preventDefault()}><span className="icon">↔</span><span>Transactions</span></a><a href="#" aria-disabled="true" tabIndex={-1} onClick={e=>e.preventDefault()}><span className="icon">◈</span><span>Dividends & interest</span></a><a href="#" aria-disabled="true" tabIndex={-1} onClick={e=>e.preventDefault()}><span className="icon">◒</span><span>Performance</span></a></nav><div className="nav-title">Research</div><nav className="nav"><a aria-label="Instruments" href="#catalogue" className={page==="catalogue"?"active":""} aria-current={page==="catalogue"?"page":undefined} onClick={e=>{e.preventDefault();setPage("catalogue")}}><span className="icon">▤</span><span>Instruments</span></a></nav><div className="nav-title">Workspace</div><nav className="nav"><a href="#" aria-disabled="true" tabIndex={-1} onClick={e=>e.preventDefault()}><span className="icon">⇧</span><span>Import</span></a><a href="#" aria-disabled="true" tabIndex={-1} onClick={e=>e.preventDefault()}><span className="icon">↗</span><span>Export</span></a><a href="#" aria-disabled="true" tabIndex={-1} onClick={e=>e.preventDefault()}><span className="icon">⚙</span><span>Settings</span></a></nav><div className="side-foot">Prototype · synthetic data</div></aside>
<main className="main"><header className="top"><div className="crumb">{page==="overview"?"Portfolio / Overview":"Research / Instruments"}</div><div className="top-right"><button disabled className="pill">TR — Test portfolio ▾</button><div className="avatar">TN</div></div></header>
<div className="content">{page==="catalogue"?<Catalogue/>:<Overview/>}</div></main></div>
);}
createRoot(document.getElementById("root")!).render(<App />);
