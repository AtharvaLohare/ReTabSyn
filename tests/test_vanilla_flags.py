"""The only allowed edits to the vanilla scripts are the protocol §5.2 flags.

Two things are checked for each of the two files:

* the set of command-line options differs from ``main`` by exactly the §5.2
  list, and nothing else in the file's option table moved;
* every added option defaults to ``None`` (or is a ``store_true``), and is
  forwarded only inside a guard, so with the flag absent the code passes exactly
  the same arguments as before.

The behavioural half of the proof is GPU check A (``assoc.env_check``): the tiny
vanilla run with no new flag must still succeed (``status.md`` §2.8).
"""
from __future__ import annotations

import ast
import subprocess

import pytest

from assoc.paths import REPO

# protocol.md §5.2, verbatim.
EXPECTED_FLAGS = {
    "pretrain.py": {"--seed", "--skip_final_sample"},
    "DPOFeatureAndTarget.py": {
        "--seed", "--learning_rate", "--batch_size", "--save_strategy",
        "--pair_split_seed", "--skip_final_sample",
        # Q15, the user's conditional approval of 2026-10-13: B needs about
        # 18 GB at S34's batch 64, which a shared V100 does not always have, so
        # the effective batch is kept at 64 as 16 x 4 accumulation steps.
        "--gradient_accumulation_steps",
        # The degenerate-perturbation guard (Q14 option (a), the user on
        # 2026-10-13). Like --skip_final_sample it is a store_true, so with the
        # flag absent the file behaves exactly as before: it still raises where
        # vanilla raises. status.md §4.3 records it as a deviation.
        "--allow_degenerate_perturbation",
        # The ", " junction (Q16, the user on 2026-10-25). Also a store_true,
        # so with the flag absent the pairs are concatenated exactly as vanilla
        # concatenates them (audit quirk #1). status.md §2.12 measures what the
        # quirk does to B: P(",") at a column boundary falls to 0.142.
        "--join_with_separator",
    },
}
# Added value-carrying flags and the call argument each one feeds.
FORWARDED = {
    "pretrain.py": {"--seed": "seed"},
    "DPOFeatureAndTarget.py": {
        "--seed": "seed",
        "--learning_rate": "learning_rate",
        "--batch_size": "per_device_train_batch_size",
        "--gradient_accumulation_steps": "gradient_accumulation_steps",
        "--save_strategy": "save_strategy",
        "--pair_split_seed": "seed",
    },
}
VANILLA_FILES = sorted(EXPECTED_FLAGS)


def _source(name: str, revision: str | None = None) -> str:
    if revision is None:
        return (REPO / name).read_text()
    out = subprocess.run(
        ["git", "show", f"{revision}:{name}"],
        cwd=REPO, capture_output=True, text=True, timeout=60,
    )
    assert out.returncode == 0, f"git show {revision}:{name} failed: {out.stderr}"
    return out.stdout


def _options(source: str) -> dict[str, ast.Call]:
    """Option string -> the ``add_argument`` call that defines it."""
    tree = ast.parse(source)
    found: dict[str, ast.Call] = {}
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "add_argument"
            and node.args
            and isinstance(node.args[0], ast.Constant)
        ):
            found[str(node.args[0].value)] = node
    return found


def _keyword(call: ast.Call, name: str):
    for kw in call.keywords:
        if kw.arg == name:
            return kw.value
    return None


@pytest.mark.parametrize("name", VANILLA_FILES)
def test_added_options_are_exactly_the_protocol_flags(name):
    before = set(_options(_source(name, "main")))
    after = set(_options(_source(name)))
    assert after - before == EXPECTED_FLAGS[name], (
        f"{name}: the added options are not the protocol §5.2 list"
    )
    assert before - after == set(), f"{name}: an option was removed"


@pytest.mark.parametrize("name", VANILLA_FILES)
def test_added_options_default_to_absent(name):
    options = _options(_source(name))
    for flag in EXPECTED_FLAGS[name]:
        call = options[flag]
        action = _keyword(call, "action")
        if action is not None:
            assert isinstance(action, ast.Constant) and action.value == "store_true", (
                f"{name} {flag}: expected action='store_true'"
            )
            assert _keyword(call, "default") is None, (
                f"{name} {flag}: a store_true flag must keep argparse's False default"
            )
            continue
        default = _keyword(call, "default")
        assert isinstance(default, ast.Constant) and default.value is None, (
            f"{name} {flag}: must default to None so that nothing is passed when it is absent"
        )


@pytest.mark.parametrize("name", VANILLA_FILES)
def test_value_flags_are_forwarded_only_when_given(name):
    """Each value flag is read only inside an ``is not None`` guard."""
    source = _source(name)
    tree = ast.parse(source)
    guards: dict[str, list[ast.If]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.If) or not isinstance(node.test, ast.Compare):
            continue
        test = node.test
        if not (len(test.ops) == 1 and isinstance(test.ops[0], ast.IsNot)):
            continue
        comparator = test.comparators[0]
        if not (isinstance(comparator, ast.Constant) and comparator.value is None):
            continue
        left = test.left
        if isinstance(left, ast.Attribute) and isinstance(left.value, ast.Name) and left.value.id == "args":
            guards.setdefault(left.attr, []).append(node)

    for flag, argument in FORWARDED[name].items():
        attribute = flag.lstrip("-")
        assert attribute in guards, f"{name}: args.{attribute} is used without an 'is not None' guard"
        bodies = "\n".join(
            ast.unparse(statement) for node in guards[attribute] for statement in node.body
        )
        assert f"args.{attribute}" in bodies, f"{name}: args.{attribute} is not read inside its guard"
        assert argument in bodies, (
            f"{name}: the guard for {flag} does not mention {argument!r} (protocol §5.2)"
        )

    # Every other read of the flag must be the guard itself.
    for flag in FORWARDED[name]:
        attribute = flag.lstrip("-")
        reads = sum(
            1
            for node in ast.walk(tree)
            if isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id == "args"
            and node.attr == attribute
        )
        guarded = sum(
            1
            for node in guards[attribute]
            for inner in ast.walk(node)
            if isinstance(inner, ast.Attribute)
            and isinstance(inner.value, ast.Name)
            and inner.value.id == "args"
            and inner.attr == attribute
        )
        assert reads == guarded, (
            f"{name}: args.{attribute} is read {reads} times but only {guarded} inside its guard"
        )


@pytest.mark.parametrize("name", VANILLA_FILES)
def test_skip_final_sample_only_guards_the_sample_call(name):
    """``--skip_final_sample`` must wrap the sample call, not change anything else."""
    tree = ast.parse(_source(name))
    found = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.If)
            and isinstance(node.test, ast.Attribute)
            and isinstance(node.test.value, ast.Name)
            and node.test.value.id == "args"
            and node.test.attr == "skip_final_sample"
        ):
            found.append(node)
    assert len(found) == 1, f"{name}: expected exactly one 'if args.skip_final_sample' block"
    node = found[0]
    body = "\n".join(ast.unparse(s) for s in node.body)
    orelse = "\n".join(ast.unparse(s) for s in node.orelse)
    assert ".sample(" not in body, f"{name}: the skip branch must not sample"
    assert ".sample(" in orelse and "to_csv" in orelse, (
        f"{name}: the else branch must still hold the original sample() and its CSV"
    )


def test_no_other_vanilla_file_changed():
    """CLAUDE.md: only these two files may differ from ``main``."""
    out = subprocess.run(
        ["git", "diff", "--name-only", "main", "--", "*.py"],
        cwd=REPO, capture_output=True, text=True, timeout=60,
    )
    assert out.returncode == 0, out.stderr
    changed = {line.strip() for line in out.stdout.splitlines() if line.strip()}
    protected = {
        "pretrain.py", "DPOFeatureAndTarget.py", "DPOUtils.py",
        "feature_correlation.py", "smote.py",
    }
    assert changed & protected == {"pretrain.py", "DPOFeatureAndTarget.py"}, (
        f"unexpected changes to vanilla files: {sorted(changed & protected)}"
    )
