# Architecture

This document defines how Radlkarte is built, supplied with data and deployed, and why.
What users see is covered by [website](website.md),
practical instructions by [development](development.md).

> [!NOTE]
> This describes the target state of the ongoing rewrite.
> The Python scripts for the data are already in place.
> The live website still runs the previous version based on Leaflet
> (`index.html`, `radlkarte.js`, `js/`), and is updated via `git pull` on the server.

## Overview

Radlkarte is a static website: there is no application server and no database.

```text
JOSM ──> route data ──┐
                      ├──> git ──> GitHub Actions ──┐
         source code ─┘                             ├──> Apache ──> browser
OpenStreetMap ──> cron job on the server ───────────┘                  ^
Nextbike, base maps, address search ───────────────────────────────────┘
```

## Constraints

- **Free of charge**: hosting and all external services must not cost anything.
- **Little tooling**: Radlkarte is maintained by volunteers.
  Editing route data must be possible without any development tools except JOSM.
- **Python scripts only use the standard library**, so that they run without installing anything.
  The tests are an exception, they need `pytest`.
- **Go easy on public services**, especially the Overpass API.

## Key Decisions

| Decision | Why | Rejected |
| --- | --- | --- |
| **MapLibre GL JS** as map engine | smooth panning and zooming because lines are drawn on the GPU, vector base maps, arrows along lines and decluttered icons are built in | Leaflet (slow, outdated), OpenLayers (no repeated arrows along lines), deck.gl, Leaflet + MapLibre hybrid |
| **Vite, TypeScript and npm** | maintainable dependencies instead of checked-in copies, errors are found before deployment | plain JavaScript without a build step |
| **Load the routes of all areas at once** | seamless map, and with compression only about as much data as one screen of base map | loading by map section, vector tiles |
| **One route file per area** | matches the responsibility of the maintainers, changes only invalidate one file in the cache | one merged file |
| **No regions in code, data model or URL** | regions only remain as list of areas in the sidebar, for statistics and for old links | switching regions |
| **OpenFreeMap** as default base map | pale style, free, no API key, no tracking | |
| **Texts separate from code**, one set per language | adding a language does not require code changes | |
| **Photon** for address search | tolerates typos, no API key | OpenCage |

Accepted disadvantages:

- MapLibre requires WebGL2.
  Old devices without it (about 7-8%) do not get a map at all.
- OpenFreeMap and Photon do not guarantee availability.
  The other base maps serve as fallback, Photon could be hosted on our own server.
- The build step raises the bar for contributing code, but not for contributing route data.

## Code Structure

| Module | Responsibility |
| --- | --- |
| `map/` | map style, layers, icons |
| `data/` | loading routes, points of interest and Nextbike |
| `ui/` | sidebar, layer switcher, search, popups |
| `state/` | URL, statistics |

Zoom-dependent styling is declared in the map style, no JavaScript runs on zoom.
There is one line layer per priority, so the order of the layers defines what is drawn on top.

## Data

### Routes

Route data is authored by hand in JOSM, validated by `prepare_network.py` and committed to git.
See [route data](route-data.md) for the format and [mapping](mapping.md) for the workflow.

### Points of Interest from OpenStreetMap

They are generated in two steps by a weekly cron job on the server and not committed to git:

1. `download_pois_from_osm.py` downloads each type per region via Overpass.
   Queries for all of Austria would time out.
   The server is used because GitHub Actions shares its IP addresses with others,
   which makes Overpass unreliable.

2. `merge_pois.py` merges the downloads into one file per type, `data/pois/<type>.geojson`.
   It removes duplicates from overlapping regions and only keeps the attributes needed for popups:

   - always: `osmType`, `osmId`, `dataDate`
   - if present: `name`, `address`, `website`, `openingHours`, `phone`, `operator`
   - public transport only: `transitType` and `lines`,
     a list of `ref` and `colour` (`colour` may be `null`)

`openingHours` is the raw value from OpenStreetMap.
The browser evaluates it with the `opening_hours` library, because the result depends on the time.

### Bike Sharing

The browser loads live data directly from Nextbike, with a single request for all areas.

## Deployment

Live deployment is on a Debian server running Apache.

Code and points of interest are updated independently of each other:

- **Code and route data**: each push to `main` triggers GitHub Actions,
  which build the website and copy it to our server.
- **Points of interest**: the cron job writes them to a directory outside of the website,
  so that a deployment can never delete them.

### Caching

Users must always get the current data without clearing their cache:

- Everything created by the build, including route data,
  has a hash of its content in the file name and is cached forever.
- `index.html` and points of interest are checked for updates each time.
- The server must compress GeoJSON, otherwise loading all areas at once is too slow.

## Statistics

Matomo counts page views per area, derived from the visible map section once the map stops moving.
The virtual URLs (`/<region>`) stay the same as before, so that the numbers remain comparable.

## Testing

- **pytest**: Python scripts, especially validation and removal of duplicates
- **Vitest**: TypeScript logic, e.g. URLs and address search
- **Playwright**: a few checks in the browser, e.g. that the map loads and permalinks work
