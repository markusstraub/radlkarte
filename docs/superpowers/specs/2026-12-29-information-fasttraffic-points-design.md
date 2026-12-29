# Point types `information` and `fasttraffic`

Status: approved 2026-12-29

## Intent

Contributors need a neutral point type for useful hints,
e.g. "the cycleway continues towards Bratislava", that does not look like a problem.
`fasttraffic` is already specified and validated, but the website silently drops such points.
Both become fully usable on the live Leaflet site, ahead of the 2026 rewrite.

## Design

| | `fasttraffic` | `information` |
| --- | --- | --- |
| Icon | red warning triangle with an oncoming car and converging speed lines | blue rounded square with a white "i" |
| Below zoom 14 | red dot | small blue square |
| Popup title | Schneller Autoverkehr | Information |
| Without `description` | fine | warning (script and JOSM style), as for `warning` |

- `yes` is the only legal value of both, `priority` and `description` work as for all other types.
- Several types on one point are an error in the validator and the JOSM style,
  even `dismount` and `nocargo`.
  On the website such a point gets one icon and one title, the first match of: `nocargo`,
  `dismount`, `fasttraffic`, `warning`, `swimming`, `information`.
  Neither a neutral note nor a bathing spot may hide a problem.
- Both are part of the existing "Problemstellen" overlay, as `swimming` is.
- The website legend explains both.
- `information` is no problem attribute:
  in `prepare_network.py` it belongs to `OTHER_POINT_CATEGORIES`.
- Validator, both JOSM styles, example data and all documentation follow the same vocabulary.

### Look of the `fasttraffic` icon

`css/fasttraffic.svg`, drawn at 33x29 px like `warning.svg`:

- Same triangle as `warning.svg`: red (`#c1121c`) border, white inside, thin black outline.
- Inside, a black car seen from the front, driving towards the viewer.
  Its shape comes from the public domain file
  [Gefahrenzeichen 14a](https://commons.wikimedia.org/wiki/File:Gefahrenzeichen_14a.svg).
- Four black speed lines converging above the car, with a clear gap to its roof.
- The car does not touch the red border.
- No number: `fasttraffic` means more than 70 kph, so e.g. "100" would sometimes be wrong.

`css/fasttraffic-side.svg` is an unused alternative:
a black car in side view with two horizontal speed lines behind it.
Markus chose the frontal car instead on 2026-12-29.

## Non-goals

- Retagging the 108 `warning` points described as "Gefahr: Freilandstraße, Tempolimit 100 km/h"
  (94 in Bruck/Leitha, 14 in Wien).
  Deferred by decision on 2026-12-29.
- `priority`-dependent icon sizes on the outgoing site, they come with the rewrite.

## Approaches

- **Extend the outgoing Leaflet site, with SVG icons the rewrite reuses** (chosen):
  usable right away, only a few lines of throwaway code.
- Wait for the rewrite: no throwaway code, but delays both types.
- Separate overlay for `information`: can be toggled on its own,
  but is extra UI in code that will be replaced.
