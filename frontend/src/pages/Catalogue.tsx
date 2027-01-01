import { useState } from "react";
import { filterInstruments } from "../features/instruments/search";
const instruments = Array.from({length:6},(_,i)=>({id:"DEMO-"+(i+1),name:["Global equity","Global income","US equity","Nasdaq income","High dividend","Quality income"][i]+" ETF (demo)",market:"XETR",currency:"EUR"}));
export function Catalogue(){
 const [query,setQuery]=useState("");
 const rows=filterInstruments(instruments, query);
 return <><div className="headline"><div><h1>Instrument catalogue</h1><p>Synthetic ETF examples — no verified market metadata yet.</p></div></div><div className="panel"><div className="panel-head"><label>Search instruments <input type="search" className="pill" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Name, identifier, market"/></label><span aria-live="polite">{rows.length} of {instruments.length}</span></div><div style={{overflowX:"auto"}}><table className="table"><thead><tr>{["Demo identifier","Name","Market","Currency","ISIN","Ticker","Issuer","TER","Distribution"].map(x=><th key={x} scope="col">{x}</th>)}</tr></thead><tbody>{rows.map(x=><tr key={x.id}><td>{x.id}</td><td>{x.name}</td><td>{x.market}</td><td>{x.currency}</td>{Array.from({length:5},(_,i)=><td key={i}>Not verified</td>)}</tr>)}{!rows.length&&<tr><td colSpan={9}>No matching instruments.</td></tr>}</tbody></table></div></div></>;
}
