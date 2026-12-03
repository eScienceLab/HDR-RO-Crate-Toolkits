"""Crates must load correctly after being written (#65).

Crates are written with `write_crate` and loaded again. The root `@id` must
not change (no trailing `/` added, see #64), and the metadata descriptor's
`about` must still point at the root.
"""
import sys
from pathlib import Path

import pytest
from fivesafe_crate_py import FiveSafesCrate

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from toolkits.services.rocrate_service import (
    initialise_snapshot,
    load_rocrate_metadata,
    write_crate,
)

DATA_DIR = Path(__file__).parent / "data"
FIXTURE_DIRS = sorted(p for p in DATA_DIR.iterdir() if p.is_dir())


def root_and_about(metadata):
    graph = {e["@id"]: e for e in metadata["@graph"]}
    about = graph["ro-crate-metadata.json"]["about"]["@id"]
    return about, graph[about]


@pytest.mark.parametrize("fixture_dir", FIXTURE_DIRS, ids=lambda p: p.name)
def test_written_crate_reloads_with_same_root_id(fixture_dir, tmp_path):
    original_root_id, _ = root_and_about(load_rocrate_metadata(fixture_dir))

    crate = FiveSafesCrate(fixture_dir, version="1.0-DRAFT")
    out = tmp_path / "out"
    write_crate(crate, fixture_dir, out)

    # the written file keeps the same root @id, and `about` still points at it
    about, root = root_and_about(load_rocrate_metadata(out))
    assert about == original_root_id
    assert "Dataset" in root["@type"]

    # and the written crate loads again with the same root
    reloaded = FiveSafesCrate(out, version="1.0-DRAFT")
    assert reloaded.root_dataset.id == original_root_id


def test_written_snapshot_reloads_with_same_root_id(tmp_path):
    fixture_dir = DATA_DIR / "5s-tes-submission"
    input_crate = FiveSafesCrate(fixture_dir, version="1.0-DRAFT")
    crate = initialise_snapshot(input_crate)
    expected_id = f"{input_crate.root_dataset['dct:isVersionOf']}/versions/3"
    assert crate.root_dataset.id == expected_id

    out = tmp_path / "out"
    write_crate(crate, fixture_dir, out)

    about, root = root_and_about(load_rocrate_metadata(out))
    assert about == expected_id
    assert "Dataset" in root["@type"]

    reloaded = FiveSafesCrate(out, version="1.0-DRAFT")
    assert reloaded.root_dataset.id == expected_id
