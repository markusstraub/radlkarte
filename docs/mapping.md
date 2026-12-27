# Mapping

How to edit the Radlkarte route data with JOSM.
For the available attributes and their meaning see [route data](route-data.md).

## Setup

1. [Install JOSM](https://josm.openstreetmap.de)
2. Get the Radlkarte files and tools as described in [development](development.md)
3. In JOSM go to `Edit > Preferences… > Map Paint Styles` and add one or both styles,
   but only activate one of them at a time:
   - [josm-radlkarte-style.mapcss](../data/josm-radlkarte-style.mapcss) for editing Radlkarte files.
     It highlights [errors and warnings](#errors-and-warnings),
     but also marks nearly everything in plain OSM data as an error.
   - [josm-radlkarte-style-no-verification.mapcss](../data/josm-radlkarte-style-no-verification.mapcss)
     for working with plain OSM data.
     It shows routes, points and `fixme`, but does not highlight mistakes.
4. Optional: add the styles to the toolbar in `Edit > Preferences… > Toolbar` to turn them on
   and off with a single click.

Due to limitations in the JOSM painting styles extra line attributes are shown differently than on
the website:

| Line attribute | Visualization |
| --- | --- |
| `steep=yes` | magenta casing |
| `unpaved=yes` | green casing |
| `boundary=radlkarte_region` | violet dashed line |

## Editing Workflow

1. Load an existing Radlkarte `GeoJSON` file, or create a new layer.
   To try out the highlighting use [radlkarte-example.geojson](../data/radlkarte-example.geojson),
   which contains errors such as `stress=4`
2. Edit routes and fix highlighted [errors and warnings](#errors-and-warnings)
3. Save the result as `GeoJSON` (not as `.osm`!)
4. Prepare (minify, add bbox,..) the .geojson with the [development tools](development.md):
   `./data/prepare_network.py [path to GeoJSON file]`.
   This overwrites the file, even if errors are reported,
   so that you can look up the reported ids in it.
   Reload it in JOSM before you continue editing, otherwise you overwrite the prepared version.
5. If errors were reported, fix them in JOSM, then save and run the script again
6. Commit and push to `git` and create a pull request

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

- a `priority` or `description` without a type, i.e. without `dismount`, `nocargo`, `warning`,
  `fasttraffic` or `swimming` set to `yes`

**Warnings**:

- an optional line attribute is explicitly set to `no`, which is redundant: remove the attribute
- a line is hidden with `disabled:priority`: a reminder to show it again when the time has come
- `fixme` is set: the element needs to be (re)evaluated or corrected
- a point with `warning` has no `description`: explain the problem
- a point has no `priority` yet: it is shown with medium prominence until reviewed.
  `prepare_network.py` only prints the number of these points
