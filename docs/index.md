# pytvtropes documentation

`pytvtropes` is a Python HTML scraper for the [tvtropes.org](https://tvtropes.org)
PmWiki. It fetches pages, parses the HTML with best-effort CSS/tag selectors
(which may break on site redesigns), and turns trope and work pages into typed
dataclasses, exposing the trope&harr;work cross-reference graph as a publishable
dataset. TVTropes has no public API; all data is extracted from HTML.

Structured metadata only — no media files are ever downloaded.

## Pages

- [getting-started.md](getting-started.md) — install, first fetch.
- [models.md](models.md) — `Trope`, `Work`, `Example` dataclasses.
- [api.md](api.md) — the public functions.
- [enumeration.md](enumeration.md) — discovering tropes via index pages.
- [dataset.md](dataset.md) — HF-publishable `tropes` / `trope_examples` configs.
- [transport.md](transport.md) — HTTP backend, throttling, anti-bot.

## The narrative graph at a glance

```
Trope (Main/ChekhovsGun)
  ├─ description: "…a rifle hanging on the wall…"
  ├─ related:     [Main/Foreshadowing, Main/RedHerring, …]
  └─ examples (edges):
        (Main/ChekhovsGun, Film/Inception,      media="Film")
        (Main/ChekhovsGun, Literature/Dune,     media="Literature")
        …
```

Each node has a canonical `tvtropes_id` of the form `<Namespace>/<Page>`.
