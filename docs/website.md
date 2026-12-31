# Website

This document defines what the Radlkarte website shows and does.
How it is built is covered by [architecture](architecture.md).

> [!NOTE]
> This describes the target state of the ongoing rewrite.
> The live website still runs the previous version, which differs in some points,
> e.g. it only shows one region at a time.

## Principles

- **Clean overview first**: the routes are the main content.
  Everything else must not distract from them, and details only appear when zooming in.
- **One seamless map**: the routes of all areas are always loaded,
  users never have to choose or switch a region.
- **Fast**: panning and zooming must be smooth.
- **Any device**: desktop, tablet and smartphone are equally important.
  See the [use cases](mapping.md#how-and-what-to-map).
- **Multilingual**: German and English, with a language switch.

## Routes

See [route data](route-data.md#routes-lines) for the meaning of the attributes.

| Attribute | Visualization |
| --- | --- |
| `stress` | line color: dark blue (`0`), light blue (`1`), orange (`2`) |
| `priority` | line width: the lower the priority, the thinner |
| `unpaved` | dashed line |
| `steep` | bristles across the line |
| `oneway` | arrows in the direction of the line, from zoom 12 |

Lines with lower priority are hidden when zoomed out:

| Priority | Thin line | Full width |
| --- | --- | --- |
| `0` | - | always |
| `1` | from zoom 12 | from zoom 14 |
| `2` | from zoom 14 | from zoom 15 |

Where lines overlap, higher priority is drawn on top, then lower stress.

## Points of Interest

### Radlkarte Points

These points are part of the [route data](route-data.md#points-of-interest-points).
Each type has its own icon.
A popup shows the type and the `description`.

- The lower the priority, the smaller the icon and the further you have to zoom in to see it.
- Icons that would overlap others are hidden until there is enough space.
- `information` and `swimming` are no problems and must not look like one.
- If a point has several types by mistake, only the first match is shown: `nocargo`, `dismount`,
  `fasttraffic`, `warning`, `swimming`, `information`.
  This way a neutral note never hides a problem.

### Other Points

- **Bike sharing**: Nextbike stations with the number of available bikes.
  Stations without bikes are gray.
- **From OpenStreetMap**: public transport stations, bicycle shops, repair stations, pumps,
  tube vending machines and drinking water.

Popups of OpenStreetMap points show address, website, opening hours,
phone and operator where available, plus a link to the source and the date of the data.
Public transport stations show their lines instead.

Points that are currently closed are gray.
Bicycle shops count as closed if their opening hours are unknown,
and on public holidays unless their opening hours say otherwise.

## Base Layers and Overlays

Exactly one base layer is active:

| Base layer | Source |
| --- | --- |
| Straßenkarte (default) | pale OpenFreeMap Positron, full OpenStreetMap details from zoom 16 |
| Luftbild | basemap.at aerial images |
| CyclOSM | CyclOSM |
| OpenCycleMap | Thunderforest |
| Weiß | empty |

Overlays can be switched on and off individually: Radlkarte points, bike sharing,
each of the six OpenStreetMap categories, and hillshading (basemap.at).

## Controls

- zoom buttons and scale
- layer switcher for base layers and overlays
- language switch
- location: show the current GPS position and follow it
- address search: tolerates typos and suggests results near the visible map section

## Sidebar

- **Übersicht**: legend and list of all areas, a click moves the map there
- **News**, **Info**, **Download** (of the route data), **Kontakt**, **Datenschutz**

## Permalinks

The URL always contains the map position, the base layer and the active overlays,
so that every view can be shared.

Old links to a region such as `radlkarte.at/#wien` keep working and move the map to that area.

## Not Planned for Now

- **Routing** on the Radlkarte network, with adjustable avoidance of stressful segments
- **Contour lines**
- **Redesign of the sidebar**: apart from translations,
  structure and content stay as they are during the rewrite
