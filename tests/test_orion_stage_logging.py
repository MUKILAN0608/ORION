"""Stage logging catalog and toggles."""

import os

from orion_stage_logging import STAGE_CATALOG, detailed_stage_logs_enabled, stage_end, stage_start


def test_stage_catalog_has_twelve_steps():
    assert len(STAGE_CATALOG) == 12
    for i in range(1, 13):
        assert i in STAGE_CATALOG
        assert STAGE_CATALOG[i]["key"]


def test_detailed_logs_default_on():
    os.environ.pop("ORION_VNEXT_DETAILED_STAGE_LOGS", None)
    assert detailed_stage_logs_enabled() is True


def test_stage_end_updates_profile():
    profile: dict = {}
    started = stage_start(1, "mission_and_routing")
    elapsed = stage_end(1, "mission_and_routing", started, profile=profile)
    assert elapsed >= 0
    assert profile["stage_seconds"]["mission_and_routing"] >= 0
