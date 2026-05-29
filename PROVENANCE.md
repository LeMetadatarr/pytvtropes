# Provenance

## Source

Data is scraped from [tvtropes.org](https://tvtropes.org), a collaborative
PmWiki cataloguing narrative tropes and the media works that use them.

`pytvtropes` reads **structured metadata only** — trope names, namespaces,
definition text, and the trope&harr;work cross-reference graph. It does not
download, host, or redistribute any media files.

## Licensing

TVTropes content is contributed by its community and made available under the
**Creative Commons Attribution-NonCommercial-ShareAlike (CC BY-NC-SA)** terms
stated on the site. Any dataset derived with this tool inherits those terms:

- **Attribution** — credit TVTropes and link back to the source page
  (each record carries a canonical `tvtropes_id` / `url`).
- **NonCommercial** — derived datasets are for research and non-commercial use.
- **ShareAlike** — redistribute derivatives under compatible terms.

## Polite scraping

- Default 1.0 s delay between requests (`pytvtropes.set_delay`).
- Browser User-Agent; no FlareSolverr / headed browser.
- Enumeration is seeded from index pages, not blind crawling.

Respect `robots.txt` and the site's terms. This client is intended for
legitimate metadata and dataset work, not bulk mirroring.
