# pytvtropes documentation

`pytvtropes` is a Python HTML scraper for the [tvtropes.org](https://tvtropes.org)
PmWiki. It fetches pages and parses the HTML with best-effort CSS/tag selectors
(which may break on site redesigns). It turns trope and work pages into typed
dataclasses, and exposes the trope-work cross-reference graph as a publishable
dataset. TVTropes has no public API, so all data comes from HTML.

The library extracts structured metadata only. It never downloads media files.

## Pages

- [getting-started.md](getting-started.md): install, first fetch.
- [models.md](models.md): `Trope`, `Work`, `Example` dataclasses.
- [api.md](api.md): the public functions.
- [enumeration.md](enumeration.md): discovering tropes via index pages.
- [dataset.md](dataset.md): HF-publishable `tropes` / `trope_examples` configs.
- [transport.md](transport.md): HTTP backend, throttling, anti-bot.
- [reverse-engineering.md](reverse-engineering.md): notes on the TVTropes search and data endpoints.

## The narrative graph at a glance

```
Trope (Main/ChekhovsGun)
  |- description: "...a rifle hanging on the wall..."
  |- related:     [Main/Foreshadowing, Main/RedHerring, ...]
  `- examples (edges):
        (Main/ChekhovsGun, Film/Inception,      media="Film")
        (Main/ChekhovsGun, Literature/Dune,     media="Literature")
        ...
```

Each node has a canonical `tvtropes_id` of the form `<Namespace>/<Page>`.
