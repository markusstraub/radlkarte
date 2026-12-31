# AGENTS.md

This file provides guidance to AI coding agents when working with code in this repository.

## What this is

Radlkarte shows recommended bicycle routes plus cycling-relevant POIs for several Austrian regions.

**This repository is mid-rewrite.**
The 2026 redesign replaces the entire frontend stack; the data tooling has already been rebuilt.

These documents are the main truth, read the relevant ones before changing anything:

- `docs/route-data.md`: route data attributes, their allowed values and meaning
- `docs/mapping.md`: which routes and points belong on the map, how to rate and edit them
- `docs/website.md`: what the website shows and does
- `docs/architecture.md`: system design, key decisions, data processes, deployment

They win over everything else in this repository, including `docs/superpowers/`, code,
the MapCSS styles, this file, `README.md` and the texts in `index.html`.
Whatever disagrees with them needs updating.
If they contradict each other, `docs/route-data.md` wins for route data attributes,
and the section "How and What to Map" of `docs/mapping.md` (including its subsections)
for the purpose of Radlkarte and the rating of routes and points.

Keep these documents really short and precise.
They only state decisions and intended behaviour, often a single line per topic is enough,
e.g. "German and English, with a language switch".
Everything else, such as detailed rules, edge cases, open questions and implementation details,
belongs in the specs and plans in `docs/superpowers/`:

- Design spec of the rewrite: `docs/superpowers/specs/2026-08-02-radlkarte-2026-design.md`
- Implementation plans: `docs/superpowers/plans/`

When a decision changes, update the main document first.

Known issues:

- in the data tooling: `docs/follow-ups.md`
- in the authored route data: run `./data/prepare_network.py` on a copy of the file

## Commands

    pytest                          # Python tests (data/test/), from the repository root
    npm install                     # dev tooling; npm, not yarn (see below)
    ./data/prepare_network.py <file>  # minify + bbox + stable ids + validate an authored GeoJSON
    npm run pois:download           # download POIs from Overpass, per region, into data/pois-raw/
    npm run pois:merge              # merge those downloads into data/pois/<type>.geojson

npm consumes anything starting with `-` as its own option, so flag arguments must follow a `--`:
`npm run pois:download -- --only-region wien`.
Without it npm warns `Unknown cli config` and the script runs with no arguments.
Plain paths pass through either way; always using `--` is the safe habit.

## Markdown

All Markdown in this repository must be formatted with [rumdl](https://rumdl.dev):
run `npx rumdl fmt <file>` on every Markdown file you change.
The rules are in `.rumdl.toml`.

`rumdl` is a dev dependency installed by `npm install`, not a global command.
If `npx` is not available, e.g. in a sandbox that hides Node, run the native binary directly:
`node_modules/@rumdl/cli-linux-x64/rumdl fmt <file>` (the directory name depends on the platform).

If a file was not formatted before, reformat it in a separate commit without any other changes,
and add the hash of that commit to `.git-blame-ignore-revs`.

## Pitfalls

**Map engine**: do not relitigate the decision to use MapLibre without reading the "Map engine"
section of the design spec.

**Route data validation**: `prepare_network.py`
and `data/josm-radlkarte-style.mapcss` follow the same rules,
keep them in sync when the attributes change.
The `-no-verification` variant only needs the changes in appearance.
`docs/mapping.md` lists all errors and warnings.
The script overwrites the file in place even if there are errors.

**`merge_pois.py`**: read this before changing it.

- Deduplication is load-bearing, not cosmetic: bruckleitha,
  wien and noe-suedost overlap around Vienna,
  and duplicates would render as plausible-looking extra markers.
- Regular POIs dedupe on the OSM `type/id` key.
  Transit cannot — the `convert` statements in the `subwayLines`/`railwayLines` queries emit one
  synthetic element per (route, stop) pair, so ids repeat by design —
  and dedupes by station name instead,
  with one shared set across the subway and railway passes so a station served by both appears once.
- Regions are refreshed independently, so their Overpass snapshots differ in age:
  sources are processed freshest-first so that the newest copy of a duplicated POI wins,
  along with its `dataDate`.
- A POI type with no source file at all is **skipped**, not written as an empty collection —
  otherwise one failed download would replace a good file with nothing
  and silently empty a map layer.
- Output is deterministic so that repeated cron runs do not churn HTTP caches.

## Legacy code being replaced

`index.html`, `radlkarte.js` and everything under `js/` are the outgoing Leaflet implementation:
one global `rkGlobal` object, region switching driven by a customised `leaflet-hash` plugin,
POIs read straight from `data/osm-overpass/`,
and every third-party library vendored as a checked-in copy rather than an npm dependency.
It is still what production serves.

Treat it as reference, not as a pattern to extend.
New work belongs in the rewrite, and the vendored libraries
(jQuery, Leaflet, turf, polylineDecorator, sidebar, geocoder, locate control, hash plugin)
are all slated for removal — `opening_hours` is the one kept, moved to npm.
