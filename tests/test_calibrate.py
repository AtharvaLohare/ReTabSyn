"""Method C: the four required checks, the pair builder and the noise gate.

Protocol §10.6 step 2 lists four checks that must pass before C trains on real
data, because the reference trainer was never executed (`status.md` §2.5):

1. with q = 1, the loss equals ``DPOUtils.DPOPositiveTrainer``'s loss exactly on
   a batch -- :func:`test_q_one_equals_the_vanilla_dpo_positive_loss`;
2. ``pref_prob`` survives TRL 0.13's preprocessing and reaches the loss --
   :func:`test_pref_prob_survives_trl_preprocessing_and_reaches_the_loss`;
3. a decoded tokenized pair shows ", " at the prompt/completion junction and
   ends with EOS -- :func:`test_tokenized_pair_has_the_comma_junction_and_eos`;
4. a short overfit run moves P(b | context) in lambda's direction --
   :func:`test_overfit_moves_the_log_ratio_in_lambdas_direction` does it on a
   tiny model on the CPU; the required run on the env-check model is the GPU
   check ``python -m assoc.b4_checks`` (``slurm/ar/b4_gpu_checks.sbatch``).

The rest of the file checks the pair builder against
``reference/ar/retabsyn_calibration.py`` (``reference/ar/`` is read-only
provenance: ``assoc/`` never imports it, a test may) and the S76 noise gate on
hand-made tables.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from assoc.calibrate import (
    PAIR_FIELDS,
    build_calibration_pairs,
    format_value,
    noise_gate,
    pair_logratio,
    pair_summary,
    serialize_pair,
    soft_dpo_positive_loss,
    trainer_classes,
    train_pairs,
)
from assoc.itemize import Itemizer
from assoc.paths import REPO
from assoc.rules import Rule

torch = pytest.importorskip("torch")

LLM = "gpt2"


# --------------------------------------------------------------------- fixtures
@pytest.fixture(scope="module")
def classes():
    return trainer_classes()


@pytest.fixture(scope="module")
def tokenizer():
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(LLM)
    tok.pad_token = tok.eos_token
    return tok


def tiny_model(seed: int = 0):
    """A small GPT-2 with the real vocabulary, built from a config: nothing is downloaded."""
    from transformers import GPT2Config, GPT2LMHeadModel

    torch.manual_seed(seed)
    return GPT2LMHeadModel(GPT2Config(n_layer=2, n_head=2, n_embd=32))


def loss_stub(cls, beta: float, lambda_reg: float, q=None):
    """A trainer instance with only the attributes ``dpo_loss`` reads.

    ``__new__`` instead of ``__init__``: the loss is a pure function of these
    few attributes, and building a real trainer would need a model, a dataset
    and an accelerator. It must be a real instance, because ``DPOUtils``'s
    zero-argument ``super()`` checks the type.
    """
    from trl.trainer.dpo_config import FDivergenceType

    obj = cls.__new__(cls)
    obj.beta = beta
    obj.lambda_reg = lambda_reg
    obj._q = q
    obj.accelerator = SimpleNamespace(device=torch.device("cpu"))
    obj.loss_type = "sigmoid"
    obj.label_smoothing = 0.0
    obj.reference_free = False
    obj.f_divergence_type = FDivergenceType.REVERSE_KL.value
    obj.f_divergence_params = None
    return obj


LOGPS = (
    torch.tensor([-1.0, -2.0, -0.5, -3.0]),      # policy chosen
    torch.tensor([-2.0, -1.0, -3.0, -3.0]),      # policy rejected
    torch.tensor([-1.5, -1.5, -1.0, -2.0]),      # reference chosen
    torch.tensor([-1.8, -1.2, -2.5, -2.5]),      # reference rejected
)


# ===================================================================== check 1
@pytest.mark.parametrize("beta", [1.0, 0.1])
def test_q_one_equals_the_vanilla_dpo_positive_loss(classes, beta):
    """Check 1: with q = 1 the soft loss IS ReTabSyn's DPO-Positive loss."""
    sys.path.insert(0, str(REPO))
    from DPOUtils import DPOPositiveTrainer

    hard, hard_chosen, hard_rejected = loss_stub(DPOPositiveTrainer, beta, 0.1).dpo_loss(*LOGPS)
    soft, soft_chosen, soft_rejected = loss_stub(
        classes["trainer"], beta, 0.1, torch.ones(len(LOGPS[0]))
    ).dpo_loss(*LOGPS)
    assert torch.equal(hard, soft), (hard.tolist(), soft.tolist())
    assert torch.equal(hard_chosen, soft_chosen)
    assert torch.equal(hard_rejected, soft_rejected)


def test_a_soft_label_changes_the_loss(classes):
    """The equality above is specific to q = 1, so q is really used."""
    sys.path.insert(0, str(REPO))
    from DPOUtils import DPOPositiveTrainer

    hard, _, _ = loss_stub(DPOPositiveTrainer, 1.0, 0.1).dpo_loss(*LOGPS)
    soft, _, _ = loss_stub(
        classes["trainer"], 1.0, 0.1, torch.full((len(LOGPS[0]),), 0.6)
    ).dpo_loss(*LOGPS)
    assert not torch.allclose(hard, soft)


def test_without_pref_prob_the_trainer_is_vanilla(classes):
    """No soft label in the batch means ordinary ReTabSyn behaviour."""
    sys.path.insert(0, str(REPO))
    from DPOUtils import DPOPositiveTrainer

    hard, _, _ = loss_stub(DPOPositiveTrainer, 1.0, 0.1).dpo_loss(*LOGPS)
    none, _, _ = loss_stub(classes["trainer"], 1.0, 0.1, None).dpo_loss(*LOGPS)
    assert torch.equal(hard, none)


def test_soft_loss_formula_by_hand():
    """The formula of §10.6 step 6, on one pair, computed by hand."""
    pc, pr, rc, rr = (torch.tensor([-1.0]), torch.tensor([-2.0]),
                      torch.tensor([-1.5]), torch.tensor([-1.8]))
    q = torch.tensor([0.75])
    beta, lam = 1.0, 0.1
    m = (-1.0 - -2.0) - (-1.5 - -1.8)          # 1.0 - 0.3 = 0.7
    expected = (
        -0.75 * np.log(1 / (1 + np.exp(-beta * m)))
        - 0.25 * np.log(1 / (1 + np.exp(beta * m)))
        + lam * max(0.0, -1.5 - -1.0)          # relu(ref_c - pol_c) = relu(-0.5) = 0
    )
    losses, chosen_rewards, rejected_rewards = soft_dpo_positive_loss(
        pc, pr, rc, rr, q, beta=beta, lambda_reg=lam
    )
    assert float(losses[0]) == pytest.approx(expected, abs=1e-6)
    assert float(chosen_rewards[0]) == pytest.approx(0.5)      # beta * (pc - rc)
    assert float(rejected_rewards[0]) == pytest.approx(-0.2)   # beta * (pr - rr)


def test_the_dpop_penalty_fires_when_the_chosen_probability_falls():
    """The DPOP term is the only part that can punish a falling chosen logp."""
    pc, pr = torch.tensor([-2.0]), torch.tensor([-2.0])
    rc, rr = torch.tensor([-1.0]), torch.tensor([-2.0])
    with_penalty, _, _ = soft_dpo_positive_loss(
        pc, pr, rc, rr, torch.tensor([1.0]), beta=1.0, lambda_reg=0.1
    )
    without, _, _ = soft_dpo_positive_loss(
        pc, pr, rc, rr, torch.tensor([1.0]), beta=1.0, lambda_reg=0.0
    )
    assert float(with_penalty - without) == pytest.approx(0.1 * 1.0, abs=1e-6)


# ===================================================================== check 2
@pytest.fixture(scope="module")
def trained_pairs():
    return [
        {
            "prompt": f"x is {i}, y is left,",
            "chosen": " z is 1",
            "rejected": " z is 0",
            "pref_prob": 0.62,
            "rule_item": "z=1",
            "lam": 0.5,
        }
        for i in range(4)
    ]


@pytest.fixture(scope="module")
def built_trainer(classes, tokenizer, trained_pairs, tmp_path_factory):
    """A real ``CalibratedDPOPositiveTrainer`` on a tiny model, on the CPU.

    The policy is perturbed away from the reference, so the implicit reward
    margin m is not 0 and the soft label actually changes the loss.
    """
    from datasets import Dataset
    from trl import DPOConfig

    policy, reference = tiny_model(0), tiny_model(0)
    with torch.no_grad():                     # move the policy off the reference
        for parameter in policy.parameters():
            parameter.add_(torch.randn_like(parameter) * 0.05)
    dataset = Dataset.from_list([{k: p[k] for k in PAIR_FIELDS} for p in trained_pairs])
    args = DPOConfig(
        beta=1.0,
        output_dir=str(tmp_path_factory.mktemp("dpo")),
        num_train_epochs=1,
        per_device_train_batch_size=2,
        learning_rate=1e-4,
        logging_steps=1,
        save_strategy="no",
        report_to=[],
        use_cpu=True,
        max_prompt_length=None,
        max_completion_length=None,
    )
    trainer = classes["trainer"](
        policy,
        reference,
        args=args,
        data_collator=classes["collator"](pad_token_id=tokenizer.pad_token_id),
        train_dataset=dataset,
        processing_class=tokenizer,
        lambda_reg=0.1,
    )
    return trainer


def test_pref_prob_survives_trl_preprocessing_and_reaches_the_loss(built_trainer):
    """Check 2: through ``tokenize_row``, the signature columns and the collator."""
    trainer = built_trainer
    assert "pref_prob" in trainer.train_dataset.column_names        # survived the map

    batch = next(iter(trainer.get_train_dataloader()))
    # The dataloader is what fills in the signature columns and drops the rest.
    assert "pref_prob" in trainer._signature_columns                # not dropped by Trainer
    assert "pref_prob" in batch                                     # survived the collator
    assert torch.allclose(batch["pref_prob"], torch.full_like(batch["pref_prob"], 0.62))

    output = trainer.concatenated_forward(trainer.model, batch)
    reference_chosen, reference_rejected = trainer.compute_ref_log_probs(batch)
    expected, _, _ = soft_dpo_positive_loss(
        output["chosen_logps"], output["rejected_logps"],
        reference_chosen, reference_rejected, batch["pref_prob"],
        beta=1.0, lambda_reg=0.1,
    )
    loss, _ = trainer.get_batch_loss_metrics(trainer.model, batch)
    assert trainer._q is not None                                   # reached the loss
    assert float(loss) == pytest.approx(float(expected.mean()), abs=1e-5)

    # ... and the number is not the one the hard loss would have produced.
    hard, _, _ = soft_dpo_positive_loss(
        output["chosen_logps"], output["rejected_logps"],
        reference_chosen, reference_rejected, torch.ones_like(batch["pref_prob"]),
        beta=1.0, lambda_reg=0.1,
    )
    assert float(hard.mean()) != pytest.approx(float(expected.mean()), abs=1e-6)


def test_the_collator_leaves_an_ordinary_batch_alone(classes, tokenizer):
    """A pair with no soft label still collates: vanilla pairs keep working."""
    collator = classes["collator"](pad_token_id=tokenizer.pad_token_id)
    examples = [
        {"prompt_input_ids": [1, 2], "chosen_input_ids": [3], "rejected_input_ids": [4]},
        {"prompt_input_ids": [5], "chosen_input_ids": [6], "rejected_input_ids": [7]},
    ]
    assert "pref_prob" not in collator.torch_call(examples)


# ===================================================================== check 3
def test_tokenized_pair_has_the_comma_junction_and_eos(tokenizer):
    """Check 3: the prompt/completion junction reproduces GReaT's own ", col is value"."""
    from trl import DPOTrainer

    row = pd.Series({"age": 42, "sex": "Male", "income": "<=50K"})
    pair = serialize_pair(row, "income", "<=50K", ">50K", __import__("random").Random(0))
    assert pair["prompt"].endswith(",")
    assert pair["chosen"].startswith(" income is ")

    tokenized = DPOTrainer.tokenize_row(
        {"prompt": pair["prompt"], "chosen": pair["chosen"], "rejected": pair["rejected"]},
        tokenizer, max_prompt_length=None, max_completion_length=None, add_special_tokens=False,
    )
    prompt_ids = tokenized["prompt_input_ids"]
    for side in ("chosen", "rejected"):
        ids = tokenized[f"{side}_input_ids"]
        tokens = tokenizer.convert_ids_to_tokens(prompt_ids + ids)
        assert tokens[len(prompt_ids) - 1] == ","                   # prompt ends with ","
        assert tokens[len(prompt_ids)].startswith("Ġ")         # completion starts " ..."
        assert ids[-1] == tokenizer.eos_token_id                    # ... and ends with EOS
        junction = tokenizer.decode(
            (prompt_ids + ids)[len(prompt_ids) - 1:len(prompt_ids) + 1]
        )
        assert junction.startswith(", ")
        assert tokenizer.decode(prompt_ids + ids) == (
            pair["prompt"] + pair[side] + tokenizer.eos_token
        )


def test_the_vanilla_junction_is_the_one_this_avoids(tokenizer):
    """Vanilla ReTabSyn joins prompt and completion with no ", " (quirk #1)."""
    vanilla_prompt, vanilla_completion = "age is 42, sex is Male", "income is <=50K"
    ours_prompt, ours_completion = "age is 42, sex is Male,", " income is <=50K"
    vanilla = tokenizer.convert_ids_to_tokens(
        tokenizer(vanilla_prompt + vanilla_completion, add_special_tokens=False)["input_ids"]
    )
    ours = tokenizer.convert_ids_to_tokens(
        tokenizer(ours_prompt + ours_completion, add_special_tokens=False)["input_ids"]
    )
    assert "," in ours[-5:] or any(t == "," for t in ours)
    assert vanilla != ours


# ===================================================================== check 4
def test_overfit_moves_the_log_ratio_in_lambdas_direction(tokenizer, tmp_path):
    """Check 4, on the CPU: with lambda > 0 the chosen value's log-ratio must rise.

    The required run on a real model is the GPU check (``assoc/b4_checks.py``);
    this one proves the same mechanism without a GPU, on a tiny model.
    """
    pairs = [
        {
            "prompt": f"age is {30 + i}, workclass is Private,",
            "chosen": " sex is Male",
            "rejected": " sex is Female",
            "pref_prob": 0.73,          # sigmoid(1.0)
            "rule_item": "sex=Male",
            "lam": 1.0,
        }
        for i in range(20)
    ]
    start = tmp_path / "start"
    tiny_model(0).save_pretrained(start)
    tokenizer.save_pretrained(start)

    from transformers import AutoModelForCausalLM

    before_model = AutoModelForCausalLM.from_pretrained(str(start)).eval()
    before = [pair_logratio(before_model, tokenizer, p) for p in pairs]

    result = train_pairs(
        pairs,
        model_dir=start,
        output_dir=tmp_path / "after",
        learning_rate=1e-3,
        epochs=20,
        batch_size=4,
        beta=1.0,
        lambda_reg=0.1,
        seed=0,
        llm=LLM,
        logging_steps=1,
        extra_config={"use_cpu": True},
    )
    after_model = AutoModelForCausalLM.from_pretrained(str(tmp_path / "after")).eval()
    after = [pair_logratio(after_model, tokenizer, p) for p in pairs]

    assert result["non_finite_losses"] == 0
    assert result["loss_first"] is not None
    assert np.mean(after) > np.mean(before)
    assert np.sum(np.array(after) > np.array(before)) > len(pairs) / 2


def test_completion_logprob_is_a_log_probability(tokenizer):
    from assoc.calibrate import completion_logprob

    model = tiny_model(0).eval()
    value = completion_logprob(model, tokenizer, "age is 30,", " sex is Male")
    assert value < 0.0


# ======================================================== the pair builder (S71)
@pytest.fixture
def region_frame():
    """12 rows in one region: 9 carry ``b=yes``, 3 are real exceptions."""
    return pd.DataFrame(
        {
            "a": ["in"] * 12,
            "b": ["yes"] * 9 + ["no"] * 3,
            "c": list("abcdefghijkl"),
        }
    )


def itemized(frame: pd.DataFrame):
    itemizer = Itemizer(numeric_cols=[], near_constant_share=1.1).fit(frame)
    return itemizer, itemizer.vocab(frame)


def test_positive_lambda_chooses_the_consequent(region_frame):
    itemizer, vocab = itemized(region_frame)
    rule = Rule(("a=in",), "b=yes", {"target": 0.75})
    pairs = build_calibration_pairs(region_frame, itemizer, vocab, [rule], [1.5], seed=0)
    assert len(pairs) == 9                      # only the rows that carry b
    assert all(p["chosen"] == " b is yes" for p in pairs)
    assert all(p["rejected"] == " b is no" for p in pairs)
    assert all(p["lam"] == pytest.approx(1.5) for p in pairs)
    assert all(p["pref_prob"] == pytest.approx(1 / (1 + np.exp(-1.5))) for p in pairs)


def test_negative_lambda_chooses_the_real_exception(region_frame):
    itemizer, vocab = itemized(region_frame)
    rule = Rule(("a=in",), "b=yes", {"target": 0.75})
    pairs = build_calibration_pairs(region_frame, itemizer, vocab, [rule], [-2.0], seed=0)
    assert len(pairs) == 3                      # only the exception rows
    assert all(p["chosen"] == " b is no" for p in pairs)
    assert all(p["rejected"] == " b is yes" for p in pairs)
    assert all(p["pref_prob"] == pytest.approx(1 / (1 + np.exp(-2.0))) for p in pairs)


def test_lambda_is_clipped_and_q_follows_the_clip(region_frame):
    itemizer, vocab = itemized(region_frame)
    rule = Rule(("a=in",), "b=yes")
    pairs = build_calibration_pairs(
        region_frame, itemizer, vocab, [rule], [9.0], lam_cap=3.0, seed=0
    )
    assert all(p["lam"] == pytest.approx(3.0) for p in pairs)
    assert all(p["pref_prob"] == pytest.approx(1 / (1 + np.exp(-3.0))) for p in pairs)


def test_a_tiny_lambda_is_skipped(region_frame):
    itemizer, vocab = itemized(region_frame)
    rule = Rule(("a=in",), "b=yes")
    assert build_calibration_pairs(
        region_frame, itemizer, vocab, [rule], [0.04], min_abs_lambda=0.05, seed=0
    ) == []


def test_pairs_per_consequent_item_are_capped(region_frame):
    itemizer, vocab = itemized(region_frame)
    rule = Rule(("a=in",), "b=yes")
    pairs = build_calibration_pairs(
        region_frame, itemizer, vocab, [rule], [1.0], max_pairs_per_item=4, seed=0
    )
    assert len(pairs) == 4


def test_overlapping_rules_sum_their_lambdas(region_frame):
    """``combine="sum"`` is what makes the raking solution a joint one (S71)."""
    itemizer, vocab = itemized(region_frame)
    rules = [Rule(("a=in",), "b=yes"), Rule(("c=a",), "b=yes")]
    pairs = build_calibration_pairs(region_frame, itemizer, vocab, rules, [0.5, 0.25], seed=0)
    by_prompt = {p["prompt"]: p for p in pairs}
    both = [p for p in pairs if " c is a," in p["prompt"] or p["prompt"].startswith("c is a,")]
    assert len(both) == 1
    assert both[0]["lam"] == pytest.approx(0.75)                 # 0.5 + 0.25
    others = [p for p in pairs if p is not both[0]]
    assert all(p["lam"] == pytest.approx(0.5) for p in others)
    assert len(by_prompt) == len(pairs)                          # one pair per row


def test_the_dominant_rule_supplies_the_rejected_value():
    """The rejected value comes from the region of the rule with the largest |lambda|."""
    frame = pd.DataFrame(
        {
            "a": ["in"] * 4 + ["out"] * 4,
            "b": ["yes", "yes", "no1", "no1", "yes", "yes", "no2", "no2"],
        }
    )
    itemizer, vocab = itemized(frame)
    weak = Rule(("a=in",), "b=yes")
    strong = Rule((), "b=yes")                   # the whole table is its region
    pairs = build_calibration_pairs(
        frame, itemizer, vocab, [weak, strong], [0.5, 2.0], seed=0
    )
    rejected = {p["rejected"] for p in pairs}
    assert rejected <= {" b is no1", " b is no2"}
    assert " b is no2" in rejected               # only the wider (dominant) region has no2


def test_a_non_finite_lambda_is_ignored(region_frame):
    itemizer, vocab = itemized(region_frame)
    rules = [Rule(("a=in",), "b=yes"), Rule(("c=a",), "b=yes")]
    pairs = build_calibration_pairs(
        region_frame, itemizer, vocab, rules, [float("nan"), 1.0], seed=0
    )
    assert len(pairs) == 1                       # only the rule with a finite lambda
    assert pairs[0]["lam"] == pytest.approx(1.0)


def test_pair_fields_and_serialization(region_frame):
    itemizer, vocab = itemized(region_frame)
    rule = Rule(("a=in",), "b=yes")
    pair = build_calibration_pairs(region_frame, itemizer, vocab, [rule], [1.0], seed=0)[0]
    assert set(PAIR_FIELDS) <= set(pair)
    assert pair["rule_item"] == "b=yes"
    assert "b is" not in pair["prompt"]           # the consequent column is never in the prompt
    assert pair["prompt"].count(",") == 2         # two context columns, each followed by ","


def test_format_value_matches_the_vanilla_formatting():
    assert format_value(3.0) == 3
    assert format_value(3.14159) == 3.1416
    assert format_value(np.int64(7)) == 7
    assert format_value("Male") == "Male"


def test_pair_summary_by_hand():
    pairs = [
        {"lam": 1.0, "pref_prob": 0.73, "rule_item": "x=1"},
        {"lam": -1.0, "pref_prob": 0.73, "rule_item": "x=1"},
        {"lam": 2.0, "pref_prob": 0.88, "rule_item": "y=2"},
    ]
    got = pair_summary(pairs)
    assert got["n_pairs"] == 3
    assert got["n_consequent_items"] == 2
    assert got["items"] == {"x=1": 2, "y=2": 1}
    assert got["share_chosen_exception"] == pytest.approx(1 / 3)
    assert got["lam"]["mean_abs"] == pytest.approx(4 / 3)


def test_pair_summary_of_no_pairs():
    assert pair_summary([])["n_pairs"] == 0


# ------------------------------------- equivalence with the reference pair builder
@pytest.fixture(scope="module")
def reference_modules():
    """Import the two reference scripts by path, without putting them on sys.path."""
    sys.path.insert(0, str(REPO))                 # the reference imports DPOUtils
    loaded = {}
    for name, filename in (("audit", "assoc_audit.py"), ("calibration", "retabsyn_calibration.py")):
        path = REPO / "reference" / "ar" / filename
        assert path.exists(), f"missing reference script {path}"
        module_name = f"ar_reference_{path.stem}"
        spec = importlib.util.spec_from_file_location(module_name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        sys.path.insert(0, str(path.parent))      # assoc_audit is imported by name
        try:
            spec.loader.exec_module(module)
        finally:
            sys.path.remove(str(path.parent))
        loaded[name] = module
    return loaded


@pytest.mark.parametrize(
    "lambdas", [[1.0], [-1.0], [0.5, 2.0], [2.0, -0.75]]
)
def test_pair_builder_agrees_with_the_reference_module(reference_modules, lambdas):
    """The port must produce the same pairs as ``reference/ar/retabsyn_calibration.py``."""
    audit = reference_modules["audit"]
    calibration = reference_modules["calibration"]
    frame = pd.DataFrame(
        {
            "a": ["in"] * 8 + ["out"] * 8,
            "b": (["yes"] * 6 + ["no"] * 2) * 2,
            "c": ["p", "q"] * 8,
        }
    )
    lhs = [("a=in",), ("c=p",)][: len(lambdas)]

    reference_itemizer = audit.Itemizer(numeric_cols=[], exclude=()).fit(frame)
    reference_vocab = list(reference_itemizer.onehot(frame).columns)
    reference_rules = [audit.Rule(items, "b=yes") for items in lhs]
    expected = calibration.build_calibration_pairs(
        frame, reference_itemizer, reference_vocab, reference_rules, lambdas,
        beta=1.0, combine="sum", seed=0,
    )

    ours_itemizer = Itemizer(numeric_cols=[], near_constant_share=1.1).fit(frame)
    ours_vocab = ours_itemizer.vocab(frame)
    assert list(ours_vocab) == list(reference_vocab)
    got = build_calibration_pairs(
        frame, ours_itemizer, ours_vocab, [Rule(items, "b=yes") for items in lhs], lambdas,
        beta=1.0, combine="sum", seed=0,
    )

    assert len(got) == len(expected)
    for mine, theirs in zip(got, expected):
        assert mine["prompt"] == theirs["prompt"]
        assert mine["chosen"] == theirs["chosen"]
        assert mine["rejected"] == theirs["rejected"]
        assert mine["pref_prob"] == pytest.approx(theirs["pref_prob"])
        assert mine["lam"] == pytest.approx(theirs["lam"])
        assert mine["rule_item"] == theirs["rule_item"]


# ============================================================ the noise gate (S76)
def _gate_frames(pool_rows: int, with_consequent: int):
    pool = pd.DataFrame(
        {
            "a": ["in"] * pool_rows,
            "b": ["yes"] * with_consequent + ["no"] * (pool_rows - with_consequent),
        }
    )
    itemizer, vocab = itemized(pool)
    return itemizer.onehot(pool, vocab)


def test_noise_gate_drops_a_rule_inside_its_wilson_interval():
    """Target 0.75 from 300 rows: Wilson is about [0.698, 0.795], so 0.76 is noise."""
    rule = Rule(("a=in",), "b=yes", {"target": 0.75, "nA_train": 300, "nAb_train": 225})
    gate = noise_gate([rule], _gate_frames(100, 76))
    entry = gate["rules"][0]
    assert entry["wilson_lo"] < 0.76 < entry["wilson_hi"]
    assert entry["skipped"] is True
    assert "Wilson" in entry["reason"]
    assert gate["n_kept"] == 0 and gate["kept_index"] == []


def test_noise_gate_keeps_a_rule_outside_its_wilson_interval():
    rule = Rule(("a=in",), "b=yes", {"target": 0.75, "nA_train": 300, "nAb_train": 225})
    gate = noise_gate([rule], _gate_frames(100, 95))
    entry = gate["rules"][0]
    assert entry["pool_conf"] == pytest.approx(0.95)
    assert entry["pool_conf"] > entry["wilson_hi"]
    assert entry["skipped"] is False
    assert gate["kept_index"] == [0]


def test_noise_gate_drops_a_rule_whose_region_the_pool_never_shows():
    rule = Rule(("a=missing",), "b=yes", {"target": 0.75, "nA_train": 300, "nAb_train": 225})
    gate = noise_gate([rule], _gate_frames(100, 95))
    entry = gate["rules"][0]
    assert entry["pool_region_rows"] == 0
    assert entry["skipped"] is True
    assert "empty" in entry["reason"]


def test_a_noisy_1000_row_target_has_a_wide_interval_and_a_quiet_one_does_not():
    """The gate is wider for a small region: that is the point of using Wilson."""
    small = Rule(("a=in",), "b=yes", {"target": 0.75, "nA_train": 20, "nAb_train": 15})
    large = Rule(("a=in",), "b=yes", {"target": 0.75, "nA_train": 800, "nAb_train": 600})
    oh = _gate_frames(100, 60)                   # a pool confidence of 0.60
    assert noise_gate([small], oh)["rules"][0]["skipped"] is True
    assert noise_gate([large], oh)["rules"][0]["skipped"] is False


def test_the_noise_gate_can_be_switched_off():
    rule = Rule(("a=in",), "b=yes", {"target": 0.75, "nA_train": 300, "nAb_train": 225})
    gate = noise_gate([rule], _gate_frames(100, 76), enabled=False)
    assert gate["rules"][0]["skipped"] is False
    assert gate["enabled"] is False


def test_the_gate_records_every_rule_it_drops():
    """S76 asks for the skipped rules to be recorded, so the record must be complete."""
    rules = [
        Rule(("a=in",), "b=yes", {"target": 0.75, "nA_train": 300, "nAb_train": 225}),
        Rule(("a=missing",), "b=yes", {"target": 0.75, "nA_train": 300, "nAb_train": 225}),
    ]
    gate = noise_gate(rules, _gate_frames(100, 76))
    assert gate["n_rules"] == 2 and gate["n_skipped"] == 2
    assert [entry["rule"] for entry in gate["rules"]] == [r.name() for r in rules]
    assert all(entry["reason"] for entry in gate["rules"])
    assert json.dumps(gate)                       # the record must be JSON-writable
