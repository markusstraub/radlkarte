# Features

NEXT STEP: keep this spec here?
we only need one spec and not many.. superpowers docs say this is superseded?

## Keep existing features

### Radlkarte website

See the definition of "Features" in [README.md](../README.md)
and the route data in [route-data.md](route-data.md)

- Route network with color representing `stress` and line width representing `priority`
  - dashed style for `unpaved=yes`
  - bristles for `steep=yes`
  - oneway arrows for `oneway=yes`
- Problem icons (both low and high zoom versions)
  - Popups with type and `description`
- Controls
  - zoom buttons
  - scale legend
  - location (go to current GPS location and keep following it)
  - geocode / search for address
  - base layer switch: (1) pale vector map with low details (2) high detail map,
    e.g. OSM mapnik (3) OpenCycleMap
  - marker layer switch (problem icons & OSM POIs)
- Sidebar with info about Radlkarte, legend, contact,..
- Permalink URL
  - zoom & location
  - POI layers
  - current region (for Matomo statistics)
- OpenStreetMap Mapnik, Cyclosm, OpenCycleMap,.. as raster base layer

### Backend

- Synchronization of the OSM based POIs for all layers  
- python scripts should work without external libraries (low barrier to contribute)

### Build system & Runtime Environment

- find out about possibilities for running Radlkarte
- decide on a build system / setup (or re-evaluate decisions I guess)

## New / improved features

- Use the most recent version of <https://github.com/maplibre/maplibre-gl-js> instead of Leaflet.
  The main goal behind this change: better performance (when drawing our Radlkarte network)
- Visually simple OpenStreetMap base layer with vector tiles
  (as an additional option to the old raster base layers)
- Load all Radlkarte areas seamlessly at once.
  Why?
  - Seamless transition for the user (instead of network parts blinking in and out)
  - Easier maintenance of Radlkarte networks
    (split the networks into areas where one person is responsible, no more overlapping parts)
  - no need to invent names for the coverage areas
- introduce priorities for problem icons (problems on prio2 routes should not be that prominent)
- introduce a new problem icon for Freilandstraßen Tempo 100
- avoid stale cached geojsons (that can't even be updated through ctrl+f5) see #48
- check if we can still have basic Mapnik for high zoom levels (full details of OSM are useful!)
- support for hillshading / contour lines in map?
- check if we introduce routing!

## Gotchas

- Until now we had absolutely no build system.
  HTML and JS were edited by hand,
  the full repo is updated via a `git pull` cron-job on a Debian server
  that servers this via a webserver.
  We can changes this but must keep the process free of charge -
  and ideally keep tooling to a minimum.
- How to handle the POI downloading process?
  Currently it is per .geojson.
  We don't want to strain the overpass API!
  Right now this is also executed via cron-job directly on the server
- A possible future feature is routing on the Radlkarte network:
  user selects start and end point and gets a route on the Radlkarte network
  (origin/destination are simply snapped to the network, no real routing on OpenStreetMap involved!)
  - User should be able to adjust sensitivity to stressful segments
    (from completely avoiding them to fully accepting them)
