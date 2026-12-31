# Mapping

This document explains how to contribute to the Radlkarte route data.
Before you start, read [how and what to map](#how-and-what-to-map) to learn which routes
and points belong on the map and how to rate them.
For the available attributes and their meaning see [route data](route-data.md).

## Ways to Contribute

There are three ways to contribute, pick the one that suits you best:

| Way | You need | You deliver |
| --- | --- | --- |
| [Describe your suggestion](#describe-your-suggestion) | nothing special | screenshots, text, .. |
| [Edit in JOSM](#edit-in-josm) | JOSM | an edited GeoJSON file |
| [Create a pull request](#create-a-pull-request) | JOSM, Python, git, GitHub account | a pull request |

### Describe Your Suggestion

Send your suggestion to a regional maintainer
(see *Kontakt* on [radlkarte.at](https://www.radlkarte.at)),
in whatever form is easiest for you, e.g. a screenshot of the map with the route drawn on it,
or a textual description.
The maintainer then adds it to the map.

### Edit in JOSM

1. [Download](https://github.com/markusstraub/radlkarte/archive/refs/heads/main.zip)
   and unzip Radlkarte, including all its existing networks.
   Do this each time you start editing, so that your file does not miss changes made by others
2. [Install JOSM](https://josm.openstreetmap.de) and [add the map styles](#josm-map-styles)
3. In JOSM open the network of a region, `data/radlkarte-<region>.geojson`
4. Edit routes and fix highlighted [errors and warnings](#errors-and-warnings)
5. Save the result as `GeoJSON` (not as `.osm`!)
6. Send the file with a short summary of what you changed to a regional maintainer
   (see *Kontakt* on [radlkarte.at](https://www.radlkarte.at))

### Create a Pull Request

This requires Python, git and a GitHub account in addition to JOSM.

1. [Fork](https://github.com/markusstraub/radlkarte/fork) and clone Radlkarte (only once)
2. [Sync your fork](#sync-your-fork) and create a new branch: `git switch -c <branch>`
3. Edit the network in JOSM as described in steps 2 to 5 of [Edit in JOSM](#edit-in-josm)
4. Prepare (minify, add bbox,..)
   and validate the .geojson with the Python script
   [`prepare_network.py`](../data/prepare_network.py).
   Run it as `./data/prepare_network.py <file>` in the root folder.
   This overwrites the file, even if errors are reported,
   so that you can look up the reported ids in it.
5. If errors were reported, fix them in JOSM, then save and run the script again
6. *Optional:* preview the result on your computer as described in [development](development.md)
7. Commit and push to `git` and create a pull request with a short summary of what you changed

#### Sync Your Fork

Your fork does not receive changes made in Radlkarte automatically.
Sync it each time before you start editing, to avoid conflicts with changes made by others:

1. Open your fork on GitHub, make sure that the `main` branch is selected,
   and click `Sync fork > Update branch`

2. Get the changes onto your computer:

   ```shell
   git switch main
   git pull
   ```

This works smoothly as long as you never commit to `main` directly,
but use a new branch for each pull request.

## JOSM Map Styles

1. In JOSM go to `Edit > Preferences > Map Paint Styles` and add one or both styles,
   but only activate one of them at a time:
   - [josm-radlkarte-style.mapcss](../data/josm-radlkarte-style.mapcss) for editing Radlkarte files.
     It highlights [errors and warnings](#errors-and-warnings),
     but also marks nearly everything in plain OSM data as an error.
   - [josm-radlkarte-style-no-verification.mapcss](../data/josm-radlkarte-style-no-verification.mapcss)
     for working with plain OSM data.
     It shows routes, points and `fixme`, but does not highlight mistakes.
2. *Optional:* add the styles to the toolbar in `Edit > Preferences > Toolbar` to turn them on
   and off with a single click.

To try out the highlighting open [radlkarte-example.geojson](../data/radlkarte-example.geojson),
which contains errors such as `stress=4`.

Due to limitations in the JOSM painting styles extra line attributes are shown differently than on
Radlkarte:

| Line attribute | Visualization |
| --- | --- |
| `steep=yes` | magenta casing |
| `unpaved=yes` | green casing |
| `boundary=radlkarte_region` | violet dashed line |

## How and What to Map

Radlkarte is a hand-picked overview of the most important cycling routes for everyday trips.

- **Target group**: safety-conscious people,
  especially those who are new to urban cycling or cycle with kids
- **Use cases**:
  - before the trip: exploring and comparing route variants, ideally on a big screen
  - during the trip: orientation on the smartphone
- **Ranking**: safety first, speed second

Radlkarte is **not**

- a map of all bicycle infrastructure: a cycle path alone is no reason to add a route,
  and good routes may use roads without any
- a copy of the official bicycle route network
- a navigation app: it does not calculate routes or give directions

> [!IMPORTANT]
> Start from a clean slate, not from an officially signed route network.
> Add routes because you know from experience and local knowledge that they are the best
> and safest way to cycle.
> The result will often overlap with official networks, but they are not the reason to add a route.

### Choosing Stress and Priority of Routes

#### Stress

`stress` rates how safe and comfortable a segment feels.
Some subjectivity is unavoidable, but ratings should be as objective and comparable as possible.

> [!TIP]
> Always ask yourself the same question:
> how relaxed would an average parent be cycling here with kids?

| Value | On the website | Choose it for | Examples |
| --- | --- | --- | --- |
| `0` | dark blue (calm) | paths separated from motor traffic, or roads with very few and slow motor vehicles | cycle paths, pedestrian zones (even if many pedestrians may slow you down) |
| `1` | light blue (medium) | mixed traffic with a moderate amount of slow motor vehicles, or separated paths that still have many danger spots with motor vehicles | 30 kph zones where the limit is mostly respected, cycle paths with many driveways and crossings |
| `2` | orange (stressful) | segments that are needed for a complete network, but are unpleasant, e.g. due to heavy motor traffic or [cramped conditions](https://www.radlobby.at/abstand) | 30 kph zones with cut-through traffic, cycle lanes right next to parked cars, country roads |

#### Priority

`priority` rates how relevant a segment is for the network.
It keeps the map readable, especially for long routes across a whole city: the lower the priority,
the thinner the line, and the further you have to zoom in to see it.

> [!TIP]
> Radlkarte aims to provide a **closed** network of bicycle routes,
> not a collection of unconnected ones.
> Where no good connection exists, add the best available alternative, even if it is dangerous,
> and rate its `stress` honestly.
>
> This also applies to the main routes alone:
> all segments with `priority=0` together must form a closed network without holes.

To decide, think of the trips a segment is typically used for.
The distances are rough guides and refer to the whole trip, not to the length of the segment.

| Value | On the website | Choose it for |
| --- | --- | --- |
| `0` | thick, visible at all zoom levels | main routes for long trips (more than 10 km) |
| `1` | thin, hidden when zoomed out | regional routes for shorter trips (3-10 km), complementing the main routes |
| `2` | thinnest, only visible when zoomed in close | local shortcuts and feeders to other routes |

> [!NOTE]
> There is a second reason to choose `priority=2`, which should be used rarely:
> the segment is a stressful but still relevant alternative to a safer route,
> usually this means stressful fast route vs. safe detour.
> The low priority keeps the visual focus on the safer route.

### Choosing Priority of Points of Interest

Use points of interest sparingly, especially prominent ones with `priority=0` or `priority=1`.
Radlkarte aims for a clean overview of routes, and too many points distract from them.

`priority` determines how prominently a point is drawn.

> [!NOTE]
> The JOSM style already shows this, but the current website still ignores the priority of points.
> It will take the priority into account after the ongoing rewrite.

For informative points (`information`, `swimming`) maintainers decide what fits the region,
e.g. Klagenfurt features bathing spots.

For problem points (`dismount`, `nocargo`, `warning`, `fasttraffic`) the priority depends on two
things: the priority of the route the point is on,
and how relevant the point is for people cycling there.
Decide as follows:

- **high**: a reason to choose a different route, e.g. a very dangerous spot,
  or stairs that are impassable with a cargo bicycle
- **medium**: good to know before the trip, but no reason to avoid the route,
  e.g. a short section where you have to dismount
- **low**: a minor inconvenience

Look up the `priority` of a problem in this decision table:

|  | POI relevance high | POI relevance medium | POI relevance low |
| --- | --- | --- | --- |
| **Route `priority=0`** | `0` | `1` | `2` |
| **Route `priority=1`** | `1` | `2` | `2` |
| **Route `priority=2`** | `2` | `2` | `2` |

## Errors and Warnings

The JOSM style highlights problems while you edit,
and `prepare_network.py` reports the same errors and warnings as text, including the reason.

| | Points | Lines | What to do |
| --- | --- | --- | --- |
| **Error** | red ring | thin gray line in a wide red area, all other styling is hidden | must be fixed, `prepare_network.py` fails |
| **Warning** | yellow ring | wide yellow casing | review when possible, `prepare_network.py` does not fail |

**Errors** for points and lines:

- no attributes at all
- an unknown attribute, e.g. the typo `upaved`, `stress` on a point or `description` on a line
- a value that is not allowed, e.g. `dismount=1` or `oneway=true` instead of `yes`, or `priority=x`

Errors for lines only:

- `priority` or `stress` is missing (unless the line is hidden with `disabled:priority`)
- both `priority` and `disabled:priority` are present
- `boundary` is combined with any route attribute

Errors for points only:

- more than one type, e.g. `dismount` and `nocargo`: choose the more important one,
  and mention the other in the `description`
- a `priority` or `description` without a type, i.e. without `dismount`, `nocargo`, `warning`,
  `fasttraffic`, `swimming` or `information` set to `yes`

**Warnings**:

- an optional line attribute is explicitly set to `no`, which is redundant: remove the attribute
- a line is hidden with `disabled:priority`: a reminder to show it again when the time has come
- `fixme` is set: the element needs to be (re)evaluated or corrected
- a point with `warning` has no `description`: explain the problem
- a point with `information` has no `description`: add the information to show
- a point has no `priority` yet: it is treated like `priority=2` until reviewed.
  `prepare_network.py` only prints the number of these points
