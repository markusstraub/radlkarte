#!/usr/bin/env python3
"""Radlkarte Network Preparation Script

This script deals with GeoJSON network files produced by JOSM,
i.e. a FeatureCollection with Points and LineStrings,
and serves these purposes:
1) reduce file size (for faster download)
2) calculate the bbox
3) stable feature order for minimum diffs after changes
   (JOSM unfortunately reorders the GeoJSON).
   for this it adds unique ids to each feature and gracefully
   handles duplicate and invalid ids.
4) human explorable file (one feature per line)
5) verify the file for mapping errors

"""
import json
import logging
import sys

logFormatter = "%(asctime)s - %(levelname)s - %(message)s"
logging.basicConfig(format=logFormatter, level=logging.INFO)

PROBLEM_ATTRIBUTES = ("dismount", "nocargo", "warning", "fasttraffic")
VALID_PRIORITIES = ("0", "1", "2")
VALID_STRESS = ("0", "1", "2")
OPTIONAL_WAY_FLAGS = ("oneway", "steep", "unpaved")
# non-problem point categories the map renders.
# Keep in sync with data/josm-radlkarte-style.mapcss, which visualises the same rules.
OTHER_POINT_CATEGORIES = ("swimming", "information")
POINT_TYPES = PROBLEM_ATTRIBUTES + OTHER_POINT_CATEGORIES
# "id" is generated, the others are remarks for maintainers
COMMON_ATTRIBUTES = ("id", "note", "fixme")
KNOWN_POINT_ATTRIBUTES = POINT_TYPES + ("priority", "description") + COMMON_ATTRIBUTES
ROUTE_ATTRIBUTES = ("priority", "stress", "disabled:priority") + OPTIONAL_WAY_FLAGS
KNOWN_WAY_ATTRIBUTES = (
    ROUTE_ATTRIBUTES + ("boundary",) + COMMON_ATTRIBUTES
)


def check_value(properties, key, allowed):
    """:returns a list with one problem description, empty if key is absent or valid"""
    if key not in properties or str(properties[key]) in allowed:
        return []
    if len(allowed) == 1:
        hint = "only '{}' is allowed".format(allowed[0])
    else:
        hint = "allowed: {}".format(", ".join(allowed))
    return ["{}={} ({})".format(key, properties[key], hint)]


def check_unknown(properties, known):
    """:returns a list with one problem description, empty if all keys are known"""
    unknown = sorted(set(properties) - set(known))
    return ["unknown attributes: {}".format(", ".join(unknown))] if unknown else []


def check_flag(properties, key):
    """Like check_value for a way flag that is either 'yes' or absent.

    An explicit 'no' is tolerated, see find_way_warnings().
    """
    if properties.get(key) == "no":
        return []
    return check_value(properties, key, ("yes",))


def validate_point_properties(feature):
    """Check a Point feature's problem-marker attributes and other categories.

    Recognized keys are problem attributes (dismount, nocargo, warning, fasttraffic),
    priority (optional), and other rendered categories (swimming, information).

    There must be at least one attribute (besides the generated id), all attributes
    must be known and have valid values, and a priority or description needs a type.
    The types must be 'yes' or absent, an explicit 'no' is an error. Only one type is
    allowed per point.

    'priority' is optional: an absent priority means the point has not been
    reviewed yet and the frontend renders it with medium prominence. It is
    deliberately not filled in here, so that unreviewed points stay
    recognisable in JOSM.

    :returns a list of human readable problem descriptions (empty if valid)
    """
    properties = feature["properties"] if feature["properties"] else {}
    if not set(properties) - {"id"}:
        return ["no attributes"]
    problems = []

    for key in POINT_TYPES:
        problems += check_value(properties, key, ("yes",))
    problems += check_value(properties, "priority", VALID_PRIORITIES)

    types = [key for key in POINT_TYPES if properties.get(key) == "yes"]
    if len(types) > 1:
        problems.append(
            "several types: {} (only one is allowed)".format(", ".join(types))
        )

    need_type = [key for key in ("priority", "description") if key in properties]
    if need_type and not any(key in properties for key in POINT_TYPES):
        problems.append(
            "{} without a type ({})".format(", ".join(need_type), ", ".join(POINT_TYPES))
        )

    return problems + check_unknown(properties, KNOWN_POINT_ATTRIBUTES)


def is_hidden_way(properties):
    """A way is hidden on purpose by renaming its priority to disabled:priority."""
    return "disabled:priority" in properties and "priority" not in properties


def validate_way_properties(feature):
    """Check a LineString feature's route attributes.

    'priority' and 'stress' are both mandatory, without them the map can not draw
    the segment. The optional flags are only ever read as 'yes'. An
    explicit 'no' is tolerated, see find_way_warnings().

    A way hidden with disabled:priority may miss the mandatory attributes.

    boundary=radlkarte_region marks the border between two regions. It is no route, so
    it must not be combined with route attributes.

    A way with NONE of these keys but with remarks (note, fixme) is valid. Unknown
    attributes and ways without any attributes are always reported.

    Keep in sync with the way rules in data/josm-radlkarte-style.mapcss.

    :returns a list of human readable problem descriptions (empty if valid)
    """
    properties = feature["properties"] if feature["properties"] else {}
    if not set(properties) - {"id"}:
        return ["no attributes"]
    unknown = check_unknown(properties, KNOWN_WAY_ATTRIBUTES)

    if "boundary" in properties:
        problems = check_value(properties, "boundary", ("radlkarte_region",))
        conflicts = [key for key in ROUTE_ATTRIBUTES if key in properties]
        if conflicts:
            problems.append(
                "boundary must not be combined with {}".format(", ".join(conflicts))
            )
        return problems + unknown

    mandatory = {"priority": VALID_PRIORITIES, "stress": VALID_STRESS}
    if not any(key in properties for key in (*mandatory, *OPTIONAL_WAY_FLAGS)):
        return unknown

    problems = []
    for key, allowed in mandatory.items():
        if key in properties:
            problems += check_value(properties, key, allowed)
        elif not is_hidden_way(properties):
            problems.append("{} is missing".format(key))
    if "priority" in properties and "disabled:priority" in properties:
        problems.append(
            "priority and disabled:priority are both present, only one is allowed"
        )
    for flag in OPTIONAL_WAY_FLAGS:
        problems += check_flag(properties, flag)
    return problems + unknown


def find_fixme_warnings(properties):
    return ["fixme={}".format(properties["fixme"])] if "fixme" in properties else []


def find_point_warnings(properties):
    warnings = find_fixme_warnings(properties)
    for key in ("warning", "information"):
        if properties.get(key) == "yes" and not properties.get("description"):
            warnings.append("{} without description".format(key))
    return warnings


def find_way_warnings(properties):
    warnings = [
        "{}=no is redundant, omit it instead".format(flag)
        for flag in OPTIONAL_WAY_FLAGS
        if properties.get(flag) == "no"
    ]
    warnings += find_fixme_warnings(properties)
    if is_hidden_way(properties):
        warnings.append("hidden from the map by disabled:priority")
    return warnings


def lacks_priority(feature):
    """Points of any type should have a priority, those without are not reviewed yet."""
    properties = feature["properties"]
    return (
        feature["geometry"]["type"] == "Point"
        and "priority" not in properties
        and any(properties.get(key) == "yes" for key in POINT_TYPES)
    )


# geometry type -> (name used in messages, function finding errors, function finding warnings)
VALIDATORS = {
    "Point": ("point", validate_point_properties, find_point_warnings),
    "LineString": ("way", validate_way_properties, find_way_warnings),
}


def enforce_int_id_in_feature_properties(feature):
    if feature["properties"] is None:
        feature["properties"] = {}
    int_id = -1
    try:
        int_id = int(feature["properties"]["id"])
    except KeyError:
        logging.info("no id in {}".format(feature["properties"]))
    except ValueError:
        logging.info("invalid id in {}".format(feature["properties"]))
    feature["properties"]["id"] = int_id


def restrict_decimal_precision(geometry):
    tuples = None
    if geometry["type"] == "LineString":
        tuples = geometry["coordinates"]
    elif geometry["type"] == "Point":
        tuples = [geometry["coordinates"]]
    else:
        logging.warning("ignoring geometry type {}".format(geometry["type"]))

    for tuple in tuples:
        tuple[0] = float("{:.5f}".format(tuple[0]).rstrip("0").rstrip("."))
        tuple[1] = float("{:.5f}".format(tuple[1]).rstrip("0").rstrip("."))


def get_max_id(features):
    ids = [feature["properties"]["id"] for feature in features]
    return max(ids)


def get_features_with_duplicate_or_invalid_ids(features):
    seen_ids = set()
    bad_features = []
    for feature in features:
        id = feature["properties"]["id"]
        if id in seen_ids or id < 0:
            bad_features.append(feature)
        seen_ids.add(id)
    return bad_features


def set_new_ids(features, start_id):
    current_id = start_id
    for feature in features:
        feature["properties"]["id"] = current_id
        current_id += 1


def calc_bbox(features):
    """
    Simple bbox calculation, returns a list of min_lon, min_lat, max_lon, max_lat.

    Won't work for datasets crossing the 180th meridian.
    """
    min_lat = 90
    max_lat = -90
    min_lon = 180
    max_lon = -180
    for feature in features:
        geometry = feature["geometry"]
        tuples = None
        if geometry["type"] == "LineString":
            tuples = geometry["coordinates"]
        elif geometry["type"] == "Point":
            tuples = [geometry["coordinates"]]
        else:
            logging.warning("ignoring geometry type {}".format(geometry["type"]))
            continue

        lats = set()
        lons = set()
        for tuple in tuples:
            lats.add(tuple[1])
            lons.add(tuple[0])
        if min(lats) < min_lat:
            min_lat = min(lats)
        if max(lats) > max_lat:
            max_lat = max(lats)
        if min(lons) < min_lon:
            min_lon = min(lons)
        if max(lons) > max_lon:
            max_lon = max(lons)

    return [min_lon, min_lat, max_lon, max_lat]


def minimize(infile, outfile):
    """Prepare infile and write it to outfile, reporting all invalid attributes.

    The output is written even if there are invalid attributes, so that the
    reported ids (which may have been newly assigned) can be found in the file.

    :returns the number of features with invalid attributes
    """
    data = None
    try:
        with open(infile, encoding=sys.getfilesystemencoding()) as json_file:
            data = json.load(json_file)
    except json.JSONDecodeError:
        logging.warning("{} is not a valid json file - skipping.".format(infile))
        return 0

    if "features" not in data:
        logging.warning("{} is not a valid geojson file - skipping.".format(infile))
        return 0

    features = data["features"]
    logging.info("{} features parsed from {}".format(len(features), infile))

    for feature in features:
        enforce_int_id_in_feature_properties(feature)
        restrict_decimal_precision(feature["geometry"])

    bad_features = get_features_with_duplicate_or_invalid_ids(features)
    max_id = max(1, get_max_id(features))
    logging.info("max id found was {}".format(max_id))
    set_new_ids(bad_features, max_id + 1)

    invalid_count = 0
    for feature in features:
        if feature["geometry"]["type"] not in VALIDATORS:
            continue
        name, validate, find_warnings = VALIDATORS[feature["geometry"]["type"]]
        for warning in find_warnings(feature["properties"]):
            logging.warning(
                "{}: {} id {}: {}".format(
                    infile, name, feature["properties"]["id"], warning
                )
            )
        problems = validate(feature)
        if problems:
            invalid_count += 1
            logging.error(
                "{}: {} id {}: {}".format(
                    infile, name, feature["properties"]["id"], "; ".join(problems)
                )
            )

    # typically many, so they are only counted
    without_priority = sum(lacks_priority(feature) for feature in features)
    if without_priority > 0:
        logging.warning(
            "{}: {} point(s) without priority".format(infile, without_priority)
        )

    id_to_feature = {feature["properties"]["id"]: feature for feature in features}
    sorted_ids = sorted(id_to_feature.keys())
    bbox = calc_bbox(features)

    with open(outfile, "w") as json_file:
        json_file.write(
            f'{{"type": "FeatureCollection", "bbox": {bbox}, "features": [\n'
        )
        for id in sorted_ids[:-1]:
            json_file.write(json.dumps(id_to_feature[id], sort_keys=True, indent=None))
            json_file.write(",\n")
        json_file.write(
            json.dumps(id_to_feature[sorted_ids[-1]], sort_keys=True, indent=None)
        )
        json_file.write("]}")
    logging.info(
        "{} features ({} with new id) written to {}".format(
            len(sorted_ids), len(bad_features), outfile
        )
    )
    return invalid_count

if __name__ == "__main__":
    if len(sys.argv) > 1:
        invalid_total = 0
        for infile in sys.argv[1:]:
            invalid_total += minimize(infile, infile)
        if invalid_total > 0:
            logging.error(
                "{} feature(s) have invalid attributes - see errors above. "
                "The prepared files were written nevertheless.".format(invalid_total)
            )
            sys.exit(1)
    else:
        print(
            "Usage: one or more geojson files to be prepared in-place as arguments. "
            "They are also written if they contain invalid attributes."
        )
