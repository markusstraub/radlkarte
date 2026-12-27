# Development

You need [Node.js](https://nodejs.org/en/download) (an LTS version),
[Python](https://www.python.org/) and git.

Create a [personal fork](https://github.com/markusstraub/radlkarte/fork), clone it,
and run `npm install` in the root folder.

To preview the site locally, e.g. to check JOSM changes before committing:

    npm run serve

Then open <http://localhost:8081> — caching is disabled.
(`npx http-server -a localhost -s` works too, on port 8080, without installing anything.)

`npm start` lists every available script with an explanation.
The ones you are most likely to want:

| Command | Purpose |
| --- | --- |
| `./data/prepare_network.py <file>` | minify, add bbox, assign ids and validate an authored GeoJSON. Overwrites the file, even if there are errors |
| `npm run pois:download` | download POI data from [OSM](https://openstreetmap.org) via Overpass, per region |
| `npm run pois:download -- --only-region <region>` | the same for one region only, e.g. `wien` |
| `npm run pois:merge` | merge the downloads into the per-type files the map reads |
| `npm run lint` | lint HTML and JavaScript |
| `pytest` | run the Python tests |

> [!NOTE]
> npm treats anything starting with `-` as its own option,
> so arguments like `--only-region` must come after a `--`:
> `npm run pois:download -- --only-region wien`.
> Without it npm warns `Unknown cli config` and the script runs with no arguments at all.
> Plain file paths are passed through either way,
> but always adding `--` is the habit that never bites.

## Deployment

**future status (not yet fully implemented)**

- Live deployment is on a Debian server running Apache.
- HTML/JS: update via GitHub Actions.
  Each commit to `main` leads to a rebuild and push of the built website to the server.
- Network GeoJSON: update via GitHub Actions as the HTML/JS part
- POI data: update via cronjob on the server
