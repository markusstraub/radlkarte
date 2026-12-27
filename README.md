# Radlkarte

[Radlkarte](https://www.radlkarte.at) is a website for desktop,
tablet & smartphone usage with the goal to provide useful hand-crafted (route) information
for cyclists.

The routes form a closed network for everyday trips: safety first, speed second.
See [What to Map](docs/mapping.md#what-to-map) for the target group and what Radlkarte is not.

> [!NOTE]
> A rewrite using MapLibre is currently in progress (as of late 2026)

![Radlkarte banner](css/radlkarte-banner.jpg)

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
- Show problematic points along the route where dismounting
  or usage of heavy/wide bicycles may not be possible
- Show POIs relevant for cycling (bike-sharing stations, bicycle shops,..)
- GPS localization (especially useful for mobile devices)
- Geocoding (address search)

## Route Data

Route data is authored by hand in JOSM and stored as `GeoJSON` in `data/`.
See [Route Data](docs/route-data.md) for the data format and [Mapping](docs/mapping.md)
for editing instructions.

## Development

See [Development](docs/development.md) for the local setup, the available commands and deployment.

## License

The license for all our code and data is [Apache 2.0](LICENSE).

This excludes [third-party libraries](docs/third-party-libraries.md), fonts and icons.

> [!NOTE]
> If you use the software and/or route data the preferred way to credit is:
> **© radlkarte.at - Radlobby Österreich**
