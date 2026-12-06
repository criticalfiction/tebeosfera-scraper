# Changelog
## 0.9.5
### Fixed
- Searching for a title with an apostrophe ("L'Eternauta", "Pif's") found nothing, because the site finds nothing for most terms that have one. If the search as typed finds nothing, it is now repeated with the apostrophe as a space, then without it. A typographic apostrophe counts as a plain one.
- The series list no longer drops exact matches. Results were cut at **Max search results** (25) after sorting, and series with the same name sort by year, so a search such as "Pulgarcito" (36 series of that name) hid the later ones, including 2014. All exact matches are now kept, up to 100; only weaker matches are cut.
- Searches no longer time out on common words. tebeosfera takes close to a minute to answer a search such as "Humo" (493 results), and the plugin gave up after 60 seconds. It now waits up to 3 minutes.
## 0.9.4
### Fixed
- Issue titles on pages where the series has a tagline under its name (for example El Jueves, "La revista para descojonarte todo el mes") no longer include the tagline: the title is now only the issue's own title ("Especial Cómics").

### Changed
- **Confirm issue selection** is now off by default.
- The issues of a series are fetched once per series, not once per book.
- A series' collection page (445 KB for a series with 2,400 issues) is downloaded once per scrape, not once per book.
## 0.9.3
### Added
- **Search Issues.** On tebeosfera a collection is sometimes a comic line or
  imprint rather than a series: a publisher's banner over comics that have
  nothing to do with each other, and often no numbering of its own (for
  example `Colección Jaimito` or `Colección Sillón Orejero`,
  with 557 unrelated issues). The collection name then says nothing about the
  issue, so searching for it finds nothing useful. A **Search Issues** button
  on the search dialog (shown when a search finds nothing) and on the series
  list (when none of the series is right) searches tebeosfera's issues by
  name instead. After you choose an issue, a dialog offers three optional
  ways to file it: the line or collection name as Alternate Series, the issue
  number as Alternate Number (the book's own Number is left alone), and the
  issue's own title as Series (Title is left alone). None is ticked by
  default, which files the issue as usual (the collection name is the Series
  and the issue number is the Number). The new **Issue Search** settings tab
  sets which are ticked and can skip the dialog. A fast rescrape of such a
  book files it the same way again, working out the choice from the
  Alternate Series and Alternate Number it already holds.
- The issue search list shows each issue's collection (cased as a name, with
  its year and publisher) and its number in separate columns, and is wide
  enough to read them.
- The issue number is now read from the issue's own page (it wins over the
  number in the collection's list), which an issue found by search needs.
## 0.9.2
### Added
- New **Credits** setting, "Authors whose signature differs from their real
  name are credited as". Some authors sign their work with a name other than
  their own (a colorist signing as `1ver2anes` is really Verane Otero). The
  choices are Signature (the default, as before), Real name,
  `Signature (Real name)` and `Real name (Signature)`. It applies to every
  credit role. When the page gives no different real name, the name is used
  as it is.
- Two more choices for that setting, `Signature (Real name) [Smart]` and
  `Real name (Signature) [Smart]`, which avoid repeating what the other part
  already says. The real name stops at the last word the signature uses,
  dropping surnames it doesn't need (`Monteys (Albert Monteys)`, not
  `Monteys (Albert Monteys Homar)`; `Juan Carlos Perez (Pepo Perez)`). It
  is never cut at a given name: the first name, or a name with two or more
  parts still after it (`Daniel` in Jorge Daniel Fernandez Castany).
  Particles count as part of the surname after them (`Del Vas`,
  `San Martin`). When the signature adds nothing to the name, it's left out
  (`Fermin Solis`, `Manel Fontdevila`). A signature that is just the first
  name (`Guillermo`) or isn't taken from the real name (`JMV`) keeps the
  whole real name and both parts. A short form of a surname is kept
  (`Jose Antonio Fernandez (Fer)`).
- `Ilustrador` / `Ilustradora` credits are now read as penciller, the same
  as `Dibujante`. The "use penciller as inker / cover artist / colorist"
  settings apply to them.
### Fixed
- Text on the Behavior and Credits tabs of the configuration dialog could be
  cut off on scaled displays: the font grew with the display but the fixed
  label and checkbox sizes didn't, so a label hid its last line ("credited
  as:") and a checkbox lost the end of its text. Both tabs now stack their
  controls, giving each label and checkbox the height its wrapped text
  needs and moving the ones below down. At 100% the layout is unchanged.
- Titles were run together when the issue page's heading has a note on
  the edition in a nested block, as in `CALAVERA LUNAR` +
  `especial 25 aniversario`, which gave `CALAVERA LUNARespecial 25
  aniversario`. The heading is now read as a whole. The text before the
  note is the series name, so the note alone is the title:
  `Especial 25 aniversario`. After an issue's own title, a note is added in
  brackets.
- Initials in author names stay upper-case: `JMV`, not `Jmv`, and
  `Jose A. Serrano`, not `Jose a. Serrano`. A word with no vowels is taken
  as an initialism, and a letter with a full stop as an initial. The
  connecting words `y`, `i` and `e` stay lower-case (`Ortega y Gasset`).
  Titles and series names are cased as before.
- Author names listed with a trailing dash (`NEVIL -`) no longer keep the
  dash, so the credit is `Nevil` instead of `Nevil -`.
- The publisher was wrong for collections published under a group and an
  imprint, listed as `Penguin Random House Grupo : Reservoir Books`. The
  scraper used the first link (the group). It now reads the publisher row
  and uses the last link (the imprint, `Reservoir Books`), as the
  collection page fallback already did.
### Changed
- `src/tbfscraper.py`: `query_issue()`, `parse_issue_page()` and
  `parse_authors()` take a `name_style` argument; added `_real_name()`,
  `_name_parts()`, `_match_signature()` and `_smart_credit()`. The issue
  title is read by `_issue_title()`; `RE_ISSUE_TITLE` was removed.
  `src/utils.py`: added `smart_name()`, used for author names.
  `src/configform.py`: added `stack_layout()`.
  `src/configuration.py`, `src/configform.py` and `src/scrapeengine.py`
  carry the new `credit_name_style_n` setting.

## 0.9.1

### Fixed

- Issues were not found for collections whose issue slug ends in a different
  publisher than the collection slug. For example, the collection
  `36_de_la_madeleine_los_2026_cartem` lists its issue as
  `36_de_la_madeleine_los_2026_panini`. For collections with no issue
  dropdown, `query_issue_refs` only accepted `/numeros/` links that started
  with the collection slug, so it rejected that issue. It now falls back to
  the issue gallery on the collection page, which lists only that
  collection's own issues. The issue number is read from the gallery caption.
  Behavior is unchanged when the dropdown or the slug match already finds
  issues.
- Publisher names shown in all caps (for example `PLANETA DE AGOSTINI`) are
  now converted to title case (`Planeta de Agostini`). This applies to series
  search results, issue pages, and the collection page fallback. Words of 2 to
  3 letters stay upper-case, since they are usually acronyms (`DC`, `ECC`,
  `EDT`). Names that already contain lower-case letters are not changed. The
  `PUBLISHER_ALIAS` setting still applies.

### Changed

- `src/tbfscraper.py`: added `_publisher_name()` and extended
  `query_issue_refs()`.
