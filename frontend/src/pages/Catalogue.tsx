import { useState } from "react";
import { filterInstruments } from "../features/instruments/search";

const instruments = [
  {
    "ticker": "FTWD",
    "isin": "IE0000QLH0G6",
    "name": "Invesco FTSE All-World UCITS ETF Dist",
    "issuer": "Invesco",
    "market": "XETR",
    "currency": "EUR",
    "source": "https://live.deutsche-boerse.com/en/etf/invesco-ftse-all-world-ucits-etf-dist?mic=XETR",
    "annualCharges": "0.15%",
    "distribution": "Quarterly",
    "issuerSource": "https://www.invesco.com/",
    "reviewedOn": "2027-01-01",
    "qualification": "Provisional — exact issuer document pending"
  },
  {
    "ticker": "JGPI",
    "isin": "IE0003UVYC20",
    "name": "JPM Global Equity Premium Income Active UCITS ETF",
    "issuer": "J.P. Morgan",
    "market": "XETR",
    "currency": "EUR",
    "source": "https://live.deutsche-boerse.com/en/etf/jpm-global-equity-premium-income-active-ucits-etf-usd-dist?mic=XETR",
    "annualCharges": "0.35%",
    "distribution": "Monthly",
    "issuerSource": "https://am.jpmorgan.com/sg/en/asset-management/per/funds/active-etf/",
    "reviewedOn": "2027-01-01",
    "qualification": "Provisional — exact issuer document pending"
  },
  {
    "ticker": "JEIP",
    "isin": "IE000U5MJOZ6",
    "name": "JPM US Equity Premium Income Active UCITS ETF",
    "issuer": "J.P. Morgan",
    "market": "XETR",
    "currency": "EUR",
    "source": "https://live.deutsche-boerse.com/en/etf/jpm-us-equity-premium-income-active-ucits-etf-usd-dist?mic=XETR",
    "annualCharges": "0.35%",
    "distribution": "Monthly",
    "issuerSource": "https://am.jpmorgan.com/sg/en/asset-management/per/funds/active-etf/",
    "reviewedOn": "2027-01-01",
    "qualification": "Provisional — exact issuer document pending"
  },
  {
    "ticker": "JEQP",
    "isin": "IE000U9J8HX9",
    "name": "JPM Nasdaq Equity Premium Income Active UCITS ETF",
    "issuer": "J.P. Morgan",
    "market": "XETR",
    "currency": "EUR",
    "source": "https://live.deutsche-boerse.com/en/etf/jpm-nasdaq-equity-premium-income-active-ucits-etf-usd-dist?mic=XETR",
    "annualCharges": "0.35%",
    "distribution": "Monthly",
    "issuerSource": "https://am.jpmorgan.com/sg/en/asset-management/per/funds/active-etf/",
    "reviewedOn": "2027-01-01",
    "qualification": "Provisional — exact issuer document pending"
  },
  {
    "ticker": "VGWD",
    "isin": "IE00B8GKDB10",
    "name": "Vanguard FTSE All-World High Dividend Yield UCITS ETF",
    "issuer": "Vanguard",
    "market": "XETR",
    "currency": "EUR",
    "source": "https://live.deutsche-boerse.com/en/etf/vanguard-ftse-all-world-high-dividend-yield-ucits-etf?mic=XETR",
    "annualCharges": "0.29%",
    "distribution": "Quarterly",
    "issuerSource": "https://www.vanguard.co.uk/",
    "reviewedOn": "2027-01-01",
    "qualification": "Provisional — exact issuer document pending"
  },
  {
    "ticker": "FGEQ",
    "isin": "IE00BYXVGZ48",
    "name": "Fidelity Global Quality Income UCITS ETF",
    "issuer": "Fidelity",
    "market": "XETR",
    "currency": "EUR",
    "source": "https://live.deutsche-boerse.com/en/etf/fidelity-global-quality-income-ucits-etf-inc-usd?mic=XETR",
    "annualCharges": "0.40%",
    "distribution": "Quarterly",
    "issuerSource": "https://www.fidelityinternational.com/",
    "reviewedOn": "2027-01-01",
    "qualification": "Provisional — exact issuer document pending"
  }
];

export function Catalogue(){
 const [query,setQuery]=useState("");
 const rows=filterInstruments(instruments, query);
 return <><div className="headline"><div><h1>Instrument catalogue</h1><p>Public reference metadata is subject to change. Charges and distribution policies are provisional; issuer document references require qualification. Portfolio data remains synthetic. No live prices.</p></div></div><div className="panel"><div className="panel-head"><label>Search instruments <input type="search" className="pill" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Name, identifier, market"/></label><span aria-live="polite">{rows.length} of {instruments.length}</span></div><div style={{overflowX:"auto"}}><table className="table"><thead><tr>{["Ticker","Name","Market","Trading currency","ISIN","Issuer","Annual charges","Distribution policy","Source","Review date","Qualification"].map(x=><th key={x} scope="col">{x}</th>)}</tr></thead><tbody>{rows.map(x=><tr key={x.isin}><td>{x.ticker}</td><td>{x.name}</td><td>{x.market}</td><td>{x.currency}</td><td>{x.isin}</td><td>{x.issuer}</td><td>{x.annualCharges}</td><td>{x.distribution}</td><td><a href={x.source}>Deutsche Börse</a> · <a href={x.issuerSource}>Issuer</a></td><td>{x.reviewedOn}</td><td>{x.qualification}</td></tr>)}{!rows.length&&<tr><td colSpan={11}>No matching instruments.</td></tr>}</tbody></table></div></div></>;
}
