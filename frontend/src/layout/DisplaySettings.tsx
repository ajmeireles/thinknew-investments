import type { Density } from "./types";

export function DisplaySettings({ density, setDensity, close, reset }: { density: Density; setDensity: (value: Density) => void; close: () => void; reset: () => void }) {
  return <div className="settings-drawer" role="dialog" aria-label="Display settings"><div className="drawer-head"><h2>Display settings</h2><button className="icon-button" aria-label="Close settings" onClick={close}>×</button></div><p>Personalize this browser-only preview.</p><label>Density<select value={density} onChange={e => setDensity(e.target.value as Density)}><option value="comfortable">Comfortable</option><option value="compact">Compact</option></select></label><div className="drawer-actions"><button className="button" onClick={reset}>Reset appearance</button><button className="pill" onClick={close}>Done</button></div></div>;
}
