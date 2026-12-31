# Radlkarte

> [!NOTE]
> This branch (`dev`) holds the Radlkarte rewrite based on MapLibre.

[Radlkarte](https://www.radlkarte.at) is a website for desktop,
tablet & smartphone usage with the goal to provide useful hand-crafted (route) information
for cyclists.

The routes form a closed network for everyday trips: safety first, speed second.
See [How and What to Map](docs/mapping.md#how-and-what-to-map) for the target group
and what Radlkarte is not.

![Radlkarte banner](css/radlkarte-banner.jpg)

## Features

- Show recommended bicycle routes
  - Three quality types of route segments: calm, medium, stressful
  - Three importance levels of route segments: main, regional, local
    - Hide parts of the recommended routes when zooming out (for a better overview)
  - Special properties of the routes
    - Oneway (arrow)
    - Steep (bristles)
    - Unpaved (dashed lines)
- Highlight problems (e.g. dismounting required) and useful information along the route
- Show POIs relevant for cycling (bike-sharing stations, bicycle shops,..)
- GPS localization (especially useful for mobile devices)
- Geocoding (address search)

See [Website](docs/website.md) for more details.

## Route Data

Route data is authored by hand in JOSM and stored as `GeoJSON` in `data/`.
See [Route Data](docs/route-data.md) for the data format and [Mapping](docs/mapping.md)
for editing instructions.

## Development

See [Development](docs/development.md) for the local setup and the available commands,
and [Architecture](docs/architecture.md) for the system design, data processes and deployment.

## License

The license for all our code and data is [Apache 2.0](LICENSE).

This excludes [third-party libraries](docs/third-party-libraries.md), fonts and icons.

> [!NOTE]
> If you use the software and/or route data the preferred way to credit is:
> **© radlkarte.at - Radlobby Österreich**
