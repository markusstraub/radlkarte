# radlkarte.at

Website for desktop, tablet & smartphone usage with the goal to provide useful (route) information for cyclists.

![radlkarte banner](css/radlkarte-banner.jpg)

> If you use the software and/or route data the preferred way to credit is: **© radlkarte.at - Radlobby Österreich**

## Features

- Show recommended bicycle routes
  - Three quality types of route segments: calm, medium, stressful
  - Three importance levels of route segments: main, regional, local
    - Hide parts of the recommended routes when zooming out (for a better overview)
  - Special properties of the routes
    - Oneway (arrow)
    - Steep (bristles)
    - Unpaved (dotted lines)
- Automatically switch to the bicycle routes of the currently viewed region
- Show problematic points along the route where dismounting or usage of heavy/wide bicycles may not be possible
- Show POIs relevant for cycling (bike-sharing stations, bicycle shops,..)
- GPS localization (especially useful for mobile devices)
- Geocoding (address search)


## Route Data

Route data is authored by hand in JOSM and stored as `GeoJSON` in `data/`.
See [Mapping](docs/mapping.md) for the attributes and editing instructions.

## Development

See [Development](docs/development.md) for the local setup, the available commands and deployment.

## License

The license for all our code and data is [here](LICENSE).

Obviously this excludes the libraries [leaflet (BSD 2-Clause)](https://leafletjs.com), font-awesome, [opening_hours.js (LGPLv3)](https://github.com/opening-hours/opening_hours.js) or jquery and the fonts.

Other exceptions:
- railway icon based on https://de.m.wikipedia.org/wiki/Datei:Train_Austria.svg
- bicycle shop icon based on cart by Alfa Design from <a href="https://thenounproject.com/browse/icons/term/cart/" target="_blank" title="cart Icons">Noun Project</a> (CC BY 3.0)
- bicycle repair station icon based on icon taken from the [OpenStreetMap-carto](https://github.com/gravitystorm/openstreetmap-carto) style licensed under CC0 public domain
- bicycle tube vending icon based on icon taken from https://github.com/cyclosm/cyclosm-cartocss-style licensed under BSD-3-Clause license
- bicycle pump icon based on icon from https://github.com/osmandapp/OsmAnd-resources
- drinking water icon based on Drinking Water by Dmitry Baranovskiy from <a href="https://thenounproject.com/browse/icons/term/drinking-water/" target="_blank" title="Drinking Water Icons">Noun Project</a> (CC BY 3.0)
