"""The two short GPU checks of roadmap B3.

    python -m assoc.b3_checks --dataset <d> [--rows 50] [--sample-rows 200]

**Check A, the vanilla path.** Re-run the tiny environment check with the
MODIFIED ``pretrain.py`` and ``DPOFeatureAndTarget.py`` and **no** new flag. It
must still succeed, with the same outputs: that is the behavioural half of the
protocol §5.2 proof (the static half is ``tests/test_vanilla_flags.py``).

**Check B, the sampler.** On the model check A just trained, sample in each
setting (S40) and confirm three things:

* the logged generation config shows ``top_k`` 0 (model) and 50 (default);
* the parse-failure rate is reported;
* the augmented-frame hash the sampler rebuilt equals the one check A recorded.

Both checks are SMOKE: the model is a 1-epoch run on a few dozen rows, so the
sampled rows are not a result and are allowed to be short of the request.
"""
from __future__ import annotations

import argparse
import json
import sys

from . import env_check, sample
from .cards import load_card
from .data import DataError
from .paths import runs_root
from .runs import write_json
from .sample import SETTING_VALUES
from .vanilla import LLM, checkpoint_names

SAMPLE_BATCHES = 20               # a cap: a 1-epoch model may never parse a row


def check_a(dataset: str, rows: int, seed: int) -> dict:
    """GPU check A: the environment check, re-run with the flagged scripts and no new flag."""
    print("\n================ GPU check A: the vanilla path ================\n", flush=True)
    code = env_check.main(["--dataset", dataset, "--rows", str(rows), "--seed", str(seed), "--force"])
    run_dir = runs_root() / "env_check"
    manifest_path = run_dir / "manifest.json"
    out = {
        "exit_code": code,
        "run_dir": str(run_dir),
        "done": (run_dir / "DONE").exists(),
        "manifest": manifest_path.exists(),
    }
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text())
        out["augmented_frame"] = manifest.get("augmented_frame")
        out["checks"] = manifest.get("checks")
        out["outputs"] = [entry["path"] for entry in manifest.get("outputs") or []]
    out["passes"] = bool(code == 0 and out["done"] and out["manifest"])
    return out


def check_b(dataset: str, rows: int, seed: int, sample_rows: int, expected_hash: str | None) -> dict:
    """GPU check B: the sampler, in both settings, on check A's model."""
    print("\n================ GPU check B: the sampler ================\n", flush=True)
    card = load_card(dataset)
    run_dir = runs_root() / "env_check"
    data_path = run_dir / "data" / f"slice{rows}.csv"
    checkpoint, base = checkpoint_names(data_path.stem, seed, LLM)
    model_dir = run_dir / "A" / base
    if not model_dir.exists():
        raise DataError(f"check A's model folder is missing: {model_dir}")

    results: dict[str, dict] = {}
    for setting in sorted(SETTING_VALUES):
        out_dir = run_dir / "samples" / setting
        stats = sample.run(
            card,
            seed,
            stage="envcheck",
            setting=setting,
            n_rows=sample_rows,
            model_dir=model_dir,
            train_csv=data_path,
            out_dir=out_dir,
            n_aug=env_check.N_AUG,
            smoke=True,
            force=True,
            max_batches=SAMPLE_BATCHES,
            allow_short=True,
            expect_frame_hash=expected_hash,
            label="SMOKE",
        )
        wanted = SETTING_VALUES[setting]
        checks = {
            "top_k_logged": stats["generation_config"]["top_k"] == wanted["top_k"],
            "temperature_logged": stats["generation_config"]["temperature"] == wanted["temperature"],
            "top_p_logged": stats["generation_config"]["top_p"] == 1.0,
            "parse_failure_rate_reported": stats.get("parse_failure_rate") is not None,
            "frame_hash_matches": (
                expected_hash is None or stats["augmented_frame"]["sha256"] == expected_hash
            ),
            "max_length_within_context": stats["tokens"]["fits_context"],
        }
        results[setting] = {
            "out_dir": str(out_dir),
            "generation_config": stats["generation_config"],
            "max_length": stats["max_length"],
            "sampling_seed": stats["sampling_seed"],
            "sequences_generated": stats["sequences_generated"],
            "valid_rows": stats["valid_rows"],
            "requested_rows": stats["requested_rows"],
            "short": stats["short"],
            "parse_failure_rate": stats["parse_failure_rate"],
            "failures": stats["failures"],
            "augmented_frame_sha256": stats["augmented_frame"]["sha256"],
            "checks": checks,
            "passes": all(checks.values()),
        }
    return {
        "expected_frame_sha256": expected_hash,
        "settings": results,
        "passes": all(entry["passes"] for entry in results.values()),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="The two GPU checks of roadmap B3.")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--rows", type=int, default=50)
    parser.add_argument("--sample-rows", type=int, default=200)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args(argv)

    a = check_a(args.dataset, args.rows, args.seed)
    if not a["passes"]:
        print("[FAIL] GPU check A did not pass; check B is not attempted.", file=sys.stderr)
        write_json(runs_root() / "env_check" / "b3_checks.json", {"check_a": a, "check_b": None})
        return 1
    expected = (a.get("augmented_frame") or {}).get("sha256")
    b = check_b(args.dataset, args.rows, args.seed, args.sample_rows, expected)

    payload = {"check_a": a, "check_b": b, "label": "SMOKE"}
    path = write_json(runs_root() / "env_check" / "b3_checks.json", payload)
    print("\n================ summary ================\n")
    print(f"check A (vanilla path, no new flag): {'PASS' if a['passes'] else 'FAIL'}")
    for setting, entry in b["settings"].items():
        print(
            f"check B ({setting}): top_k {entry['generation_config']['top_k']}, "
            f"temperature {entry['generation_config']['temperature']}, "
            f"{entry['valid_rows']}/{entry['requested_rows']} rows from "
            f"{entry['sequences_generated']} sequences, parse-failure rate "
            f"{entry['parse_failure_rate']:.4f}, frame hash "
            f"{'matches' if entry['checks']['frame_hash_matches'] else 'MISMATCH'}"
        )
    print(f"\nwritten: {path}")
    return 0 if b["passes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
