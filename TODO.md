# TODO — pytvtropes

- [ ] **CI**: no `.github/workflows` yet. Wire up the `OpenVoiceOS/gh-automations`
  reusable workflows (`@dev`) for lint / test / alpha+release. Until then there
  is no automated version bump or PyPI publish.
- [ ] Deeper enumeration: `iter_tropes` does a shallow single-level walk over seed
  indexes; add recursion into sub-indexes with a visited-set and request budget.
- [ ] Work pages: richer parsing (release year, creator, franchise links) beyond
  the trope list; handle disambiguation/franchise pages explicitly.
- [ ] Laconic pages (`Laconic/<Trope>`) for one-line trope summaries.
- [ ] Pagination / very large trope pages: confirm all folders are captured when
  TVTropes lazy-loads example sections.
- [ ] `datasets`-native loader script (`tvtropes.py`) exposing the two configs to
  `load_dataset` directly, plus a dataset card.
- [ ] Resumable bulk export with a progress sidecar (mirror pyiafd's `export/`).
