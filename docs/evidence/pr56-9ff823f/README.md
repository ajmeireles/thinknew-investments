# PR #56 — synthetic frontend acceptance evidence

- Functional head: `9ff823f532e58dab777e31b7046b84cf794332a6`
- Tested PR merge commit: `2c067fb94f3ac44231ccf9f117b723e12b63b27b`
- Base: `d92c68db1b7efe3b97b05b103b7b27ac02dcfb5b`
- [CI PASS](https://github.com/ajmeireles/thinknew-investments/actions/runs/53217812324); [frontend PASS](https://github.com/ajmeireles/thinknew-investments/actions/runs/53217812036); deployment skipped.
- Source: [frontend-acceptance artifact 18432771844](https://github.com/ajmeireles/thinknew-investments/actions/runs/53217812036/artifacts/18432771844), 6,311,511 bytes, SHA-256 `173874495ca4c1966a726429a5e6c367227e31222d200757dd014bc7c4b80c8e`, expires 2027-01-08. Original ZIP hash verified and archive integrity checked. Full original ZIP also retained in the PO's private backup.
- Original unmodified PNG subset and original [browser](acceptance.md) and [auth](auth-acceptance.md) reports. Verify locally with `sha256sum -c SHA256SUMS`. Images show synthetic fixtures only; no real records, credentials or identity data. This archive is not a new test execution.

## Visual review — 2027-01-01

Implementation coordinator inspected all nine original captures below (not independent visual certification). Each screenshot is a full-page view of the unconfigured synthetic preview. No blocking visual issue observed for this DEV increment. Interactive claims remain based on the separately recorded browser tests.

| Width | Homepage | Login | Dashboard |
| --- | --- | --- | --- |
| 320 | [PNG](home-320.png) — wordmark and entry CTA visible, headings wrap, cards stack; dividend currency wraps in demo tile; section nav hidden. | [PNG](login-320.png) — branding and access explanation visible; disabled sign-in/create controls clearly reflect missing configuration. | [PNG](dashboard-320.png) — single-column cards and charts, synthetic notice visible. Table exceeds available width; remaining columns accessible through horizontal scroll per browser test, not all visible simultaneously. Icon-only navigation. |
| 768 | [PNG](home-768.png) — legible wordmark, entry CTA, two-column feature cards; section nav hidden. | [PNG](login-768.png) — stacked hero and centered form; disabled controls and configuration notice. | [PNG](dashboard-768.png) — compact icon rail, two-column summary, stacked panels; all four transaction columns visible. |
| 1440 | [PNG](home-1440.png) — desktop navigation, entry CTA, two-column hero and three-column features; brand and demo label visible. | [PNG](login-1440.png) — split layout, brand, clear hosted-auth explanation; disabled buttons in unconfigured preview. | [PNG](dashboard-1440.png) — four summary cards, full sidebar, two-column panels and all transaction columns visible. |

Additional previously inspected sample: 1024 px dashboard shows full-width transaction table. Automated overflow tests cover 320, 375, 390, 768, 1024 and 1440 px. Static screenshot review does not prove focus, scroll, dark mode, WCAG conformance, translations or real authentication. The independent audit's P2 and P3 reservations remain open. No merge or deployment authorization.
