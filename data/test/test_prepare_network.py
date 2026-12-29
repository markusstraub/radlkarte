#!/usr/bin/env python3

"""
Run these unit tests with pytest from the repository root.
"""

import filecmp
import json
import subprocess
import sys
from pathlib import Path

import prepare_network

FIXTURE_DIR = Path(__file__).parent
INPUT_GEOJSON = FIXTURE_DIR / "test.geojson"
EXPECTED_GEOJSON = FIXTURE_DIR / "expected.geojson"


def test_minify_josm_export(tmp_path):
    output = tmp_path / "output.geojson"
    prepare_network.minimize(INPUT_GEOJSON, output)
    assert filecmp.cmp(output, EXPECTED_GEOJSON, shallow=False)


def test_minify_again(tmp_path):
    output = tmp_path / "output.geojson"
    prepare_network.minimize(INPUT_GEOJSON, output)
    prepare_network.minimize(output, output)
    assert filecmp.cmp(output, EXPECTED_GEOJSON, shallow=False)


def point(**properties):
    """A minimal Point feature for validation tests."""
    return {"geometry": {"type": "Point"}, "properties": properties}


def test_valid_problem_point_has_no_problems():
    assert prepare_network.validate_point_properties(point(warning="yes", priority="0")) == []


def test_fasttraffic_is_a_recognised_problem_attribute():
    assert prepare_network.validate_point_properties(point(fasttraffic="yes")) == []


def test_absent_priority_is_allowed():
    """Absence means 'not reviewed yet' - the frontend defaults it to 1."""
    assert prepare_network.validate_point_properties(point(dismount="yes")) == []


def test_unknown_point_attributes_are_reported():
    """The typical cases are typos and line attributes that ended up on a point."""
    feature = point(warning="yes", priority="1", stress="2", Warnung="ja")
    assert prepare_network.validate_point_properties(feature) == [
        "unknown attributes: Warnung, stress"
    ]


def test_all_documented_point_attributes_are_known():
    for key in ("dismount", "nocargo", "warning", "fasttraffic", "swimming", "information"):
        feature = point(id=1, priority="0", description="Engstelle", **{key: "yes"})
        assert prepare_network.validate_point_properties(feature) == []


def test_several_types_on_one_point_are_reported():
    """Even dismount and nocargo must not be combined."""
    assert prepare_network.validate_point_properties(point(nocargo="yes", dismount="yes")) == [
        "several types: dismount, nocargo (only one is allowed)"
    ]
    feature = point(information="yes", swimming="yes", warning="yes", description="x")
    assert prepare_network.validate_point_properties(feature) == [
        "several types: warning, swimming, information (only one is allowed)"
    ]


def test_type_with_invalid_value_does_not_count_as_several_types():
    feature = point(dismount="yes", nocargo="no")
    assert prepare_network.validate_point_properties(feature) == [
        "nocargo=no (only 'yes' is allowed)"
    ]


def test_note_and_fixme_are_allowed_on_points_and_ways():
    remarks = {"note": "ask the city", "fixme": "check again after construction"}
    assert prepare_network.validate_point_properties(point(**remarks)) == []
    assert prepare_network.validate_point_properties(point(**remarks, warning="yes")) == []
    assert prepare_network.validate_way_properties(way(**remarks, priority="1", stress="1")) == []


def test_description_without_a_type_is_reported():
    assert prepare_network.validate_point_properties(point(description="Engstelle")) == [
        "description without a type (dismount, nocargo, warning, fasttraffic, swimming, information)"
    ]


def test_priority_without_a_type_is_reported():
    types = "(dismount, nocargo, warning, fasttraffic, swimming, information)"
    assert prepare_network.validate_point_properties(point(priority="1")) == [
        f"priority without a type {types}"
    ]
    assert prepare_network.validate_point_properties(point(priority="1", note="x")) == [
        f"priority without a type {types}"
    ]
    assert prepare_network.validate_point_properties(point(priority="1", description="x")) == [
        f"priority, description without a type {types}"
    ]


def test_description_with_an_invalid_type_value_is_reported_only_once():
    for value in ("true", "no"):
        feature = point(description="Engstelle", warning=value)
        assert prepare_network.validate_point_properties(feature) == [
            f"warning={value} (only 'yes' is allowed)"
        ]


def test_problem_attribute_with_wrong_value_is_reported():
    problems = prepare_network.validate_point_properties(point(warning="true"))
    assert len(problems) == 1
    assert "warning=true" in problems[0]


def test_invalid_priority_is_reported():
    problems = prepare_network.validate_point_properties(point(warning="yes", priority="3"))
    assert len(problems) == 1
    assert "priority=3" in problems[0]


def test_integer_valued_attributes_are_accepted():
    """JOSM writes strings, but hand-edited files may contain numbers."""
    assert prepare_network.validate_point_properties(point(warning="yes", priority=1)) == []


def test_several_problems_are_all_reported():
    """Multiple invalid values on the same point are all reported."""
    problems = prepare_network.validate_point_properties(point(warning="true", priority="9"))
    assert len(problems) == 2
    assert "warning=true" in problems[0]
    assert "priority=9" in problems[1]


def test_minimize_returns_invalid_point_count(tmp_path):
    source = tmp_path / "input.geojson"
    source.write_text(
        '{"type": "FeatureCollection", "features": ['
        '{"type": "Feature", "properties": {"id": 1, "warning": "yes"},'
        ' "geometry": {"type": "Point", "coordinates": [16.3, 48.2]}},'
        '{"type": "Feature", "properties": {"id": 2, "priority": "7"},'
        ' "geometry": {"type": "Point", "coordinates": [16.4, 48.3]}}]}',
        encoding="utf-8",
    )
    assert prepare_network.minimize(source, tmp_path / "out.geojson") == 1


def test_swimming_is_a_valid_point_category():
    """swimming=yes marks a bathing spot - a rendered category, not a problem."""
    assert prepare_network.validate_point_properties(point(swimming="yes")) == []


def test_swimming_with_wrong_value_is_reported():
    """swimming with any other value is reported."""
    problems = prepare_network.validate_point_properties(point(swimming="pool"))
    assert len(problems) == 1
    assert "swimming=pool" in problems[0]


def test_features_without_attributes_are_reported():
    """The generated id does not count as an attribute."""
    for validate, geometry_type in (
        (prepare_network.validate_point_properties, "Point"),
        (prepare_network.validate_way_properties, "LineString"),
    ):
        for properties in (None, {}, {"id": 1}):
            feature = {"geometry": {"type": geometry_type}, "properties": properties}
            assert validate(feature) == ["no attributes"]


def test_information_must_be_yes():
    text = "Radweg nach Bratislava"
    assert prepare_network.validate_point_properties(point(information="yes")) == []
    assert prepare_network.validate_point_properties(point(information=text)) == [
        f"information={text} (only 'yes' is allowed)"
    ]


def test_information_is_unknown_on_ways():
    feature = way(priority="1", stress="1", information="yes")
    assert prepare_network.validate_way_properties(feature) == [
        "unknown attributes: information"
    ]


def way(**properties):
    """A minimal LineString feature for validation tests."""
    return {"geometry": {"type": "LineString"}, "properties": properties}


def test_valid_way_has_no_problems():
    feature = way(priority="0", stress="2", oneway="yes", steep="yes", unpaved="yes")
    assert prepare_network.validate_way_properties(feature) == []


def test_integer_valued_way_attributes_are_accepted():
    assert prepare_network.validate_way_properties(way(priority=1, stress=0)) == []


def test_way_values_outside_the_vocabulary_are_all_reported():
    feature = way(priority="x", stress="4", oneway="true", steep="1", unpaved="true")
    problems = prepare_network.validate_way_properties(feature)
    assert [problem.split(" ")[0] for problem in problems] == [
        "priority=x",
        "stress=4",
        "oneway=true",
        "steep=1",
        "unpaved=true",
    ]


def test_way_missing_one_of_the_mandatory_pair_is_reported():
    assert prepare_network.validate_way_properties(way(stress="1")) == ["priority is missing"]
    assert prepare_network.validate_way_properties(way(priority="1")) == ["stress is missing"]


def test_way_with_only_an_optional_flag_misses_both_mandatory_attributes():
    assert prepare_network.validate_way_properties(way(oneway="yes")) == [
        "priority is missing",
        "stress is missing",
    ]


def test_unknown_way_attributes_are_reported():
    feature = way(priority="1", stress="1", upaved="yes", description="Baustelle")
    assert prepare_network.validate_way_properties(feature) == [
        "unknown attributes: description, upaved"
    ]
    assert prepare_network.validate_way_properties(way(border_type="territorial")) == [
        "unknown attributes: border_type"
    ]


def test_way_with_only_remarks_is_valid():
    """Remarks alone do not make it a route."""
    assert prepare_network.validate_way_properties(way(id=1, note="x", fixme="yes")) == []


def write_network(path, *features):
    path.write_text(
        json.dumps({"type": "FeatureCollection", "features": features}), encoding="utf-8"
    )


def located(feature, id):
    """Turn a validation-only feature into one that minimize() can process."""
    coordinates = [16.3, 48.2]
    if feature["geometry"]["type"] == "LineString":
        coordinates = [[16.3, 48.2], [16.4, 48.3]]
    return {
        "type": "Feature",
        "properties": {**feature["properties"], "id": id},
        "geometry": {**feature["geometry"], "coordinates": coordinates},
    }


def test_cli_reports_every_error_of_every_file_and_fails(tmp_path):
    first = tmp_path / "first.geojson"
    second = tmp_path / "second.geojson"
    write_network(
        first,
        located(way(priority="1", stress="1", oneway="true"), 11),
        located(point(warning="true"), 12),
        located(way(priority="1", stress="1"), 13),
        located(way(stress="1"), 14),
    )
    write_network(second, located(way(priority="x", stress="x"), 21))

    result = subprocess.run(
        [sys.executable, prepare_network.__file__, str(first), str(second)],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 1
    errors = [line for line in result.stderr.splitlines() if " - ERROR - " in line]
    assert [line.split(" - ERROR - ")[1] for line in errors] == [
        f"{first}: way id 11: oneway=true (only 'yes' is allowed)",
        f"{first}: point id 12: warning=true (only 'yes' is allowed)",
        f"{first}: way id 14: priority is missing",
        f"{second}: way id 21: priority=x (allowed: 0, 1, 2); stress=x (allowed: 0, 1, 2)",
        "4 feature(s) have invalid attributes - see errors above. "
        "The prepared files were written nevertheless.",
    ]
    assert "bbox" in json.loads(first.read_text())
    assert "bbox" in json.loads(second.read_text())


def test_optional_way_flags_with_value_no_are_not_errors():
    feature = way(priority="1", stress="1", oneway="no", steep="no", unpaved="no")
    assert prepare_network.validate_way_properties(feature) == []


def test_cli_warns_about_redundant_flags_but_succeeds(tmp_path):
    source = tmp_path / "input.geojson"
    write_network(source, located(way(priority="1", stress="1", oneway="no", steep="no", unpaved="no"), 11))

    result = subprocess.run(
        [sys.executable, prepare_network.__file__, str(source)],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    warnings = [line for line in result.stderr.splitlines() if " - WARNING - " in line]
    assert [line.split(" - WARNING - ")[1] for line in warnings] == [
        f"{source}: way id 11: oneway=no is redundant, omit it instead",
        f"{source}: way id 11: steep=no is redundant, omit it instead",
        f"{source}: way id 11: unpaved=no is redundant, omit it instead",
    ]


def test_point_types_with_value_no_are_errors():
    """Unlike the optional way flags, which tolerate a redundant 'no'."""
    feature = point(
        dismount="no", nocargo="no", warning="no", fasttraffic="no", swimming="no",
        information="no",
    )
    assert prepare_network.validate_point_properties(feature) == [
        "dismount=no (only 'yes' is allowed)",
        "nocargo=no (only 'yes' is allowed)",
        "warning=no (only 'yes' is allowed)",
        "fasttraffic=no (only 'yes' is allowed)",
        "swimming=no (only 'yes' is allowed)",
        "information=no (only 'yes' is allowed)",
    ]


def test_point_priority_no_is_an_error():
    problems = prepare_network.validate_point_properties(point(warning="yes", priority="no"))
    assert problems == ["priority=no (allowed: 0, 1, 2)"]


def test_way_hidden_with_disabled_priority_may_miss_the_mandatory_pair():
    hidden = {"disabled:priority": "2"}
    assert prepare_network.validate_way_properties(way(**hidden, stress="1")) == []
    assert prepare_network.validate_way_properties(way(**hidden, oneway="yes")) == []


def test_other_values_of_a_hidden_way_are_still_checked():
    hidden = {"disabled:priority": "2"}
    problems = prepare_network.validate_way_properties(way(**hidden, stress="4", oneway="true"))
    assert problems == ["stress=4 (allowed: 0, 1, 2)", "oneway=true (only 'yes' is allowed)"]


def test_way_with_both_priority_and_disabled_priority_is_reported():
    feature = way(**{"disabled:priority": "2"}, priority="1", stress="1")
    assert prepare_network.validate_way_properties(feature) == [
        "priority and disabled:priority are both present, only one is allowed"
    ]


def test_cli_warns_about_hidden_ways_but_succeeds(tmp_path):
    source = tmp_path / "input.geojson"
    write_network(source, located(way(**{"disabled:priority": "2"}, stress="1"), 11))

    result = subprocess.run(
        [sys.executable, prepare_network.__file__, str(source)],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    warnings = [line for line in result.stderr.splitlines() if " - WARNING - " in line]
    assert [line.split(" - WARNING - ")[1] for line in warnings] == [
        f"{source}: way id 11: hidden from the map by disabled:priority"
    ]


def cli_warnings(path):
    """Run the script, expect success, and return the text of all logged warnings."""
    result = subprocess.run(
        [sys.executable, prepare_network.__file__, str(path)], capture_output=True, text=True
    )
    assert result.returncode == 0
    lines = [line for line in result.stderr.splitlines() if " - WARNING - " in line]
    return [line.split(" - WARNING - ")[1] for line in lines]


def test_cli_warns_about_every_fixme(tmp_path):
    source = tmp_path / "input.geojson"
    write_network(
        source,
        located(way(priority="1", stress="1", fixme="yes"), 11),
        located(point(dismount="yes", priority="1", fixme="still closed?"), 12),
    )
    assert cli_warnings(source) == [
        f"{source}: way id 11: fixme=yes",
        f"{source}: point id 12: fixme=still closed?",
    ]


def test_cli_warns_about_warning_points_without_description(tmp_path):
    source = tmp_path / "input.geojson"
    write_network(
        source,
        located(point(warning="yes", priority="1"), 11),
        located(point(warning="yes", priority="1", description=""), 12),
        located(point(warning="yes", priority="1", description="Engstelle"), 13),
        located(point(dismount="yes", priority="1"), 14),
    )
    assert cli_warnings(source) == [
        f"{source}: point id 11: warning without description",
        f"{source}: point id 12: warning without description",
    ]


def test_cli_only_counts_points_without_priority(tmp_path):
    source = tmp_path / "input.geojson"
    write_network(
        source,
        located(point(nocargo="yes"), 11),
        located(point(swimming="yes"), 12),
        located(point(dismount="yes", priority="1"), 13),
        located(point(note="not a type, so it needs no priority"), 14),
    )
    assert cli_warnings(source) == [f"{source}: 2 point(s) without priority"]


def test_cli_does_not_mention_priority_if_all_points_have_one(tmp_path):
    source = tmp_path / "input.geojson"
    write_network(source, located(point(dismount="yes", priority="1"), 11))
    assert cli_warnings(source) == []


def test_region_boundary_is_a_valid_way():
    feature = way(id=1, boundary="radlkarte_region", note="x", fixme="y")
    assert prepare_network.validate_way_properties(feature) == []


def test_boundary_with_another_value_is_reported():
    assert prepare_network.validate_way_properties(way(boundary="political")) == [
        "boundary=political (only 'radlkarte_region' is allowed)"
    ]


def test_boundary_must_not_be_combined_with_route_attributes():
    feature = way(boundary="radlkarte_region", priority="1", oneway="yes")
    assert prepare_network.validate_way_properties(feature) == [
        "boundary must not be combined with priority, oneway"
    ]


def test_boundary_is_unknown_on_points():
    assert prepare_network.validate_point_properties(point(boundary="radlkarte_region")) == [
        "unknown attributes: boundary"
    ]


def test_cli_warns_about_information_points_without_description(tmp_path):
    source = tmp_path / "input.geojson"
    write_network(
        source,
        located(point(information="yes", priority="1"), 11),
        located(point(information="yes", priority="1", description=""), 12),
        located(point(information="yes", priority="1", description="Radweg"), 13),
        located(point(fasttraffic="yes", priority="1"), 14),
    )
    assert cli_warnings(source) == [
        f"{source}: point id 11: information without description",
        f"{source}: point id 12: information without description",
    ]
