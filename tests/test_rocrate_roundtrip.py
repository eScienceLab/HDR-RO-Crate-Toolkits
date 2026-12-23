"""Crates must load correctly after being written (#65).

Crates are written with `write_crate` and loaded again. The root `@id` must
not change (no trailing `/` added, see #64), and the metadata descriptor's
`about` must still point at the root.
"""
import sys
import shutil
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
WC_FIXTURE_DIRS = [p for p in FIXTURE_DIRS if p.name.endswith('-wc')]
SNAPSHOT_FIXTURE_DIRS = [p for p in FIXTURE_DIRS if p.name.endswith('-snapshot')]

def root_and_about(metadata):
    graph = {e["@id"]: e for e in metadata["@graph"]}
    about = graph["ro-crate-metadata.json"]["about"]["@id"]
    return about, graph[about]


@pytest.mark.parametrize("fixture_dir", WC_FIXTURE_DIRS, ids=lambda p: p.name)
def test_written_working_copy_crate_reloads_with_same_root_id(fixture_dir, tmp_path):
    out = tmp_path / fixture_dir.name
    shutil.copytree(fixture_dir, out)

    original_root_id, _ = root_and_about(load_rocrate_metadata(out))

    crate = FiveSafesCrate(out, version="1.0-DRAFT")
    write_crate(crate, out, out)

    # the written file keeps the same root @id, and `about` still points at it
    about, root = root_and_about(load_rocrate_metadata(out))
    assert about == original_root_id
    assert "Dataset" in root["@type"]

    # and the written crate loads again with the same root
    reloaded = FiveSafesCrate(fixture_dir, version="1.0-DRAFT")
    assert reloaded.root_dataset.id == original_root_id


@pytest.mark.parametrize("fixture_dir", SNAPSHOT_FIXTURE_DIRS, ids=lambda p: p.name)
def test_snapshot_crate_cannot_be_overwritten(fixture_dir, tmp_path):
    out = tmp_path / fixture_dir.name
    shutil.copytree(fixture_dir, out)

    crate = FiveSafesCrate(out, version="1.0-DRAFT")
    with pytest.raises(FileExistsError) as excinfo:
        write_crate(crate, out, out)
    assert "holds a snapshot, which must not be overwritten" in str(excinfo.value)


def test_written_snapshot_reloads_with_same_root_id(tmp_path):
    fixture_dir = DATA_DIR / "5s-tes-submission-wc"
    input_crate = FiveSafesCrate(fixture_dir, version="1.0-DRAFT")
    crate = initialise_snapshot(input_crate,2)
    expected_id = f"{input_crate.root_dataset['dct:isVersionOf']}/versions/2"
    assert crate.root_dataset.id == expected_id

    out = tmp_path / "out-snapshot"
    write_crate(crate, fixture_dir, out)

    about, root = root_and_about(load_rocrate_metadata(out))
    assert about == expected_id
    assert "Dataset" in root["@type"]

    reloaded = FiveSafesCrate(out, version="1.0-DRAFT")
    assert reloaded.root_dataset.id == expected_id
