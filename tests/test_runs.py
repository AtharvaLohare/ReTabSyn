"""Run utilities: seeding, manifests, DONE and retry handling (protocol §2.2-§2.4)."""
from __future__ import annotations

import json
import random

import numpy as np

from assoc.runs import (
    DONE,
    MANIFEST,
    RunRecorder,
    count_rows,
    is_done,
    package_versions,
    prepare_run_dir,
    seed_all,
)


def test_seed_all_is_reproducible():
    seed_all(7)
    first = (random.random(), np.random.rand())
    seed_all(7)
    second = (random.random(), np.random.rand())
    assert first == second


def test_seed_all_reports_what_it_seeded():
    seeded = seed_all(3)
    assert seeded["python"] == 3
    assert seeded["numpy"] == 3
    assert "torch" in seeded


def test_prepare_run_dir_keeps_a_finished_folder(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    (run / DONE).write_text("done\n")
    (run / "keep.txt").write_text("x")
    prepare_run_dir(run)
    assert (run / "keep.txt").exists(), "a folder with DONE is never recomputed"


def test_prepare_run_dir_deletes_an_unfinished_folder(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    (run / "partial.txt").write_text("x")
    prepare_run_dir(run)
    assert run.exists() and not (run / "partial.txt").exists()


def test_prepare_run_dir_force_clears_a_finished_folder(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    (run / DONE).write_text("done\n")
    (run / "old.txt").write_text("x")
    prepare_run_dir(run, force=True)
    assert not (run / "old.txt").exists() and not is_done(run)


def test_count_rows_excludes_the_header(tmp_path):
    csv = tmp_path / "t.csv"
    csv.write_text("a,b\n1,2\n3,4\n")
    assert count_rows(csv) == 2
    assert count_rows(tmp_path / "t.json") is None


def test_manifest_has_every_protocol_field(tmp_path):
    src = tmp_path / "in.csv"
    src.write_text("a\n1\n")
    rec = RunRecorder(tmp_path / "run", config={"k": 1}, seeds={"seed_all": {"python": 0}})
    rec.add_input(src)
    out = tmp_path / "run" / "out.csv"
    out.write_text("a\n1\n2\n")
    rec.add_output(out)
    rec.note("extra", {"hello": "world"})
    path = rec.finish()

    manifest = json.loads(path.read_text())
    for field in (
        "dataset", "card_sha256", "git", "command", "config", "inputs",
        "env_lock_sha256", "versions", "slurm", "seeds", "started", "finished", "outputs",
    ):
        assert field in manifest, f"manifest is missing {field}"
    assert manifest["outputs"][0]["rows"] == 2
    assert len(next(iter(manifest["inputs"].values()))) == 64
    assert manifest["extra"] == {"hello": "world"}
    assert is_done(tmp_path / "run"), "DONE must be written after the manifest"
    assert (tmp_path / "run" / MANIFEST).exists()


def test_manifest_records_the_card(tmp_path, tiny):
    from tests.conftest import base_card, card_from

    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric))
    rec = RunRecorder(tmp_path / "run2", card=card)
    manifest = rec.manifest()
    assert manifest["dataset"] == card.name
    assert manifest["card_sha256"] == card.sha256
    assert manifest["card_status"] == "CONFIRMED"


def test_package_versions_records_the_stack():
    versions = package_versions()
    for name in ("python", "torch", "transformers", "trl", "be-great", "numpy", "pandas"):
        assert name in versions
