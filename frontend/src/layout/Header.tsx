import type { Page } from "./types";
import { ProfileMenu } from "./ProfileMenu";
import type { ComponentProps } from "react";

export type Palette = "default" | "soft" | "bw" | "nano" | "radiant" | "house" | "chiptune";

const paletteNames: Record<Palette, string> = {
  default: "Default", soft: "Soft", bw: "B&W", nano: "Nano", radiant: "Radiant", house: "House", chiptune: "Chiptune"
};

export type Menu = "language" | "palette" | "profile" | "settings" | null;
type Props = { page: Page; navCollapsed: boolean; toggleNav: () => void; theme: "light" | "dark"; toggleTheme: () => void; palette: Palette; selectPalette: (value: Palette) => void; menu: Menu; setMenu: (value: Menu) => void; refreshing: boolean; refresh: () => void; profile: ComponentProps<typeof ProfileMenu> };

export function Header({ page, navCollapsed, toggleNav, theme, toggleTheme, palette, selectPalette, menu, setMenu, refreshing, refresh, profile }: Props) {
  return <header className="top">
        <div className="top-left"><button className="icon-button menu-button" aria-label={navCollapsed ? "Open menu" : "Close menu"} onClick={toggleNav}>{navCollapsed ? "☰" : "☰"}</button><div className="brand-title">ThinkNew Financial</div><div className="crumb">{page === "overview" ? "Portfolio / Overview" : page === "holdings" ? "Portfolio / Demo portfolio" : page === "account" ? "Workspace / Account" : "Research / Instruments"}</div></div>
        <div className="top-right">
          <button className="top-control" aria-label="Language" disabled title="Translations not implemented">English</button>
          <div className="menu-anchor"><button className="icon-button" aria-label="Change theme" aria-haspopup="menu" aria-expanded={menu === "palette"} onClick={() => setMenu(menu === "palette" ? null : "palette")}>◉</button>{menu === "palette" && <div className="top-menu palette-menu" role="menu">{(Object.keys(paletteNames) as Palette[]).map(item => <button role="menuitem" key={item} className={item === palette ? "selected" : ""} onClick={() => selectPalette(item)}>{paletteNames[item]}</button>)}</div>}</div>
          <button className="icon-button" aria-label={theme === "light" ? "Toggle dark mode" : "Toggle light mode"} onClick={toggleTheme}>{theme === "light" ? "☾" : "☀"}</button>
          <button className="icon-button" aria-label="Settings" onClick={() => setMenu(menu === "settings" ? null : "settings")}>⚙</button>
          <button className="icon-button" aria-label="Refresh" disabled={refreshing} onClick={() => void refresh()}>↻</button>
          <ProfileMenu {...profile} />
        </div>
      </header>;
}
