import argparse
import os
import random
import numpy as np
import pandas as pd

from dataset_utils import comma_columns, load_split
from fd_spec import FDSet, canonicalize
from datasets import Dataset, DatasetDict, concatenate_datasets
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.tree import DecisionTreeRegressor
from transformers import AutoTokenizer, AutoModelForCausalLM
from trl import  DPOConfig
from scipy.special import softmax

from custom_begreat import FDGReaT
from fd_metrics import candidate_texts, format_cell

from smote import generate_smote_synthetic

from DPOUtils import suggest_synthetic_count, calculate_max_seq_len, DPOPositiveTrainer


def _fmt_value(val):
    """Format a cell the way GReaT serializes it, so pairs match training text."""
    if pd.isna(val):
        return str(val)
    if isinstance(val, (float, np.floating)):
        val = round(float(val), 4)
        if val == int(val):
            val = int(val)
    elif isinstance(val, (int, np.integer)):
        val = int(val)
    return str(val).strip()


def _float_decimals(series):
    """The most decimal places a float column is written with in training text.

    A perturbed number is drawn uniformly inside a quantile, so it arrives with
    six decimals. Written as-is, "budget is 95321.418207" beside real budgets
    like "120000.0" lets the model tell chosen from rejected by its digits
    alone. Rounding it to the column's own precision leaves only the value.
    """
    best = 0
    for v in pd.unique(series.dropna()):
        s = format_cell(v, series.dtype)
        if "." in s and "e" not in s:
            best = max(best, len(s.split(".", 1)[1].rstrip("0")))
    return min(best, 6)


def _perturbed_text(value, clean, dtype, decimals):
    """Text for a perturbed cell, written the way training text writes its column."""
    if not isinstance(value, str) and (pd.isna(value) or
                                       (isinstance(value, (int, float, np.number)) and np.isinf(value))):
        value = clean
    kind = getattr(dtype, "kind", None)
    if kind in ("i", "u"):
        return str(int(round(float(value))))
    if kind == "f":
        return str(float(round(float(value), decimals)))
    return format_cell(value, dtype)


def _span_pair(row, perturbed_row, order, perturbed_cols, dtypes, decimals, terminator):
    """One Type I/II preference pair in a given column order.

    The prompt is every column before the first perturbed one, then that
    column's name; the completions run from its value to the last perturbed
    cell -- usually just the one value:

        prompt   : "semester is Fall, dept_name is Physics, ..., grade is"
        chosen   : " A-,"       (real value)
        rejected : " C+,"       (perturbed value)

    This replaces pairs built in the table's fixed order, whose completions ran
    to the end of the row. Every one of those ended "..., tot_cred is N" plus
    EOS, and DPO taught the model exactly that: after DPO 127 of 200 rows ended
    with tot_cred (7 of 200 before), and 67 of the 81 discarded rows were
    missing grade because the row had already stopped.

    GReaT pretrains on a fresh random order per row, so `order` is shuffled per
    pair and the pair looks like the text the model already knows. The
    perturbed cell lands at a random position rather than last: the paper
    (section 3.4) puts all other columns first, but that would make the
    perturbed column the one every row ends with -- the same habit again.

    The completion ends with `terminator` rather than EOS unless the span
    reaches the last column, for the reason given in make_fd_pair.
    """
    pos = sorted(order.index(c) for c in set(perturbed_cols))
    start, end = pos[0], pos[-1]
    first = order[start]
    ctx = ", ".join(f"{c} is {format_cell(row[c], dtypes[c])}" for c in order[:start])
    prompt = f"{ctx}, {first} is" if ctx else f"{first} is"
    perturbed = set(perturbed_cols)

    def cell(c, rejected):
        if rejected and c in perturbed:
            return _perturbed_text(perturbed_row[c], row[c], dtypes[c], decimals.get(c, 6))
        return format_cell(row[c], dtypes[c])

    def completion(rejected):
        rest = "".join(f", {c} is {cell(c, rejected)}" for c in order[start + 1:end + 1])
        return f" {cell(first, rejected)}{rest}"

    return {
        "prompt": prompt,
        "chosen": completion(False),
        "rejected": completion(True),
        "completion_suffix": "" if end == len(order) - 1 else terminator,
    }


def make_fd_pair(row, fd, fdset, columns, rng, terminator=",", dtypes=None, reference=None):
    """Build ONE cell-scoped preference pair that isolates a functional dependency.

    The determinant is stated, the prompt stops immediately before the dependent
    value, and the two completions are just that value -- correct vs wrong:

        prompt   : "age is 39, ..., education is Bachelors, education-num is"
        chosen   : " 13"
        rejected : " 11"

    Why the prompt is cut here rather than at a column boundary: TRL's DPO loss
    sums log-probabilities over whatever sits in the completion field. Hand it a
    whole row and the one token that differs is drowned out by the ~100 tokens
    that do not, diluting the signal to almost nothing. Cutting the pair this way
    puts the loss exactly on the cell the FD governs -- restricting the span by
    construction instead of editing the loss function.

    `terminator` is what the completion should end with. It matters because TRL
    appends an EOS token to every completion (dpo_trainer.py:587), and
    DPOPositiveTrainer's own term -- lambda_reg * relu(ref_chosen_logps -
    policy_chosen_logps) -- forces the chosen sequence's total log-probability
    up. That sum includes the appended EOS, so both the DPO margin and the
    regulariser push P(EOS | "... education-num is 13") upward: the model is
    trained to END THE ROW at the FD cell. Nothing pushes back, because Type I
    and Type II are the only pairs whose completions reach a real row end and
    they never see this context. University went from 0.44% to 84.38% malformed
    rows, 107,997 of 108,000 discards being rows that simply stopped.

    Emitting "," instead makes the same two terms push P("," | "... is 13") up,
    which is the true continuation -- GReaT joins fields with ", ". The pair
    carries the terminator rather than the trainer deciding, because the
    tokenizer hook is a staticmethod and can only see the row.

    `columns` sets the order the prompt states columns in: the table's order,
    or a shuffled one (pair_order="random").

    With `dtypes` (column -> training dtype) and `reference` (the training
    frame), cells are written as GReaT's training text writes them; see
    fd_metrics.format_cell. Without them the legacy _fmt_value is used, which
    turns a whole-number float into an int and so writes "2249" for a BRFSS
    column the model only ever saw as "2249.0".

    Returns None when the row cannot produce a usable pair (unseen determinant,
    or a dependent domain with only one value to choose from).
    """
    key = fd.key(row)
    mapping = fdset.mappings[fd.id]
    if key not in mapping:
        return None

    correct = mapping[key]
    correct_c = canonicalize(correct)
    domain = fdset.domain(fd)
    if len(domain) < 2:
        return None
    # Draw by index rather than filtering the domain first: a high-cardinality
    # FD has ~17,000 values, and rebuilding that filtered list once per row cost
    # more than everything else in pair construction combined.
    wrong = None
    for _ in range(8):
        candidate = domain[rng.randrange(len(domain))]
        if candidate != correct_c:
            wrong = candidate
            break
    if wrong is None:  # tiny domain, repeatedly drew the correct value
        alt = [v for v in domain if v != correct_c]
        if not alt:
            return None
        wrong = alt[rng.randrange(len(alt))]

    # Context: every column before the dependent, with the determinants forced in
    # (the FD is unanswerable if its determinant has not been stated yet).
    cut = list(columns).index(fd.dependent) if fd.dependent in columns else len(columns)
    prefix = [c for c in list(columns)[:cut] if c != fd.dependent]
    for c in fd.determinant:
        if c not in prefix:
            prefix.append(c)

    if dtypes is None:
        prompt = ", ".join(f"{c} is {_fmt_value(row[c])}" for c in prefix)
        correct_text, wrong_text = _fmt_value(correct), _fmt_value(wrong)
    else:
        prompt = ", ".join(f"{c} is {format_cell(row[c], dtypes[c])}" for c in prefix)
        correct_text, wrong_text = candidate_texts(fd, [correct_c, wrong], dtypes, reference)
    prompt = f"{prompt}, {fd.dependent} is" if prompt else f"{fd.dependent} is"
    # A dependent that ends the row is followed by EOS, not the terminator, so
    # the suffix must stay empty. "Ends the row" means every other column is
    # already in the prompt -- NOT that the dependent sat last in `columns`:
    # a determinant moved up from after the dependent leaves the dependent last
    # even when it was second-to-last. Testing the original position trained a
    # "," where the row really ends in ~1/(n(n-1)) of pairs (the pretrained
    # model's own answer there was "<value><|endoftext|>").
    cols = list(columns)
    is_last = len(prefix) == len(cols) - 1
    return {
        "prompt": prompt,
        "chosen": f" {correct_text}",
        "rejected": f" {wrong_text}",
        "completion_suffix": "" if is_last else terminator,
    }


def create_perturbed_dataset(df, target, p=0.1, shuffle=False, tau=1.0, min_corr_threshold=0.1, Q=10, perturb_target_prob=0.5,
                             fdset=None, type_proportions=None, cell_terminator=",",
                             pair_order="random"):
    """
    Create perturbed dataset based on correlation between column pairs.
    
    Args:
        df (pd.DataFrame): Input dataframe
        target (str): Target column name
        p (float): Probability of selecting additional pair
        shuffle (bool): Whether to shuffle the dataset
        tau (float): Temperature parameter for softmax
        min_corr_threshold (float): Minimum correlation threshold
        Q (int): Number of quantiles for numerical columns
        perturb_target_prob (float): Probability of perturbing only target column vs correlation-based perturbation
        fdset (FDSet): when given, enables Type III (FD-targeted) pairs. When
            None every code path below is exactly as it was, including the RNG
            draw sequence -- "set the probability to zero" is NOT the same as
            "do not run the code", since an extra random() call shifts every
            later draw and would change the Type I/II pairs too.
        type_proportions (dict): {"type1": .., "type2": .., "type3": ..}, used
            only when fdset is given.
        cell_terminator (str): what a Type III completion ends with instead of
            the EOS token TRL appends. See make_fd_pair for why this exists.
        pair_order (str): "random" builds every pair in its own shuffled
            column order, scoped to the perturbed cell(s) and written as
            GReaT's training text writes each column -- see _span_pair.
            "table" is the original construction, byte for byte: fixed column
            order, Type I/II completions running to the end of the row, legacy
            number formatting. `shuffle` never changed the text, so every run
            before pair_order existed was "table" whatever shuffle said.
    """
    if pair_order not in ("random", "table"):
        raise ValueError(f"pair_order must be 'random' or 'table', got {pair_order!r}")
    random.seed(42)
    np.random.seed(42)
    
    # Step 1: Calculate correlation matrix
    from feature_correlation import create_combined_correlation_matrix
    # Create a copy to avoid modifying the original dataframe
    df = df.copy().dropna().reset_index(drop=True)
    corr_matrix = create_combined_correlation_matrix(df)
    abs_corr = np.abs(corr_matrix.values)
    print("Correlation matrix shape:", corr_matrix.shape)
    print("Correlation matrix:", corr_matrix)
    
    # Step 2: Convert correlations to sampling probabilities
    # Fill NaN values with 0
    abs_corr = np.nan_to_num(abs_corr, nan=0.0)
    # Zero out diagonal first (self-correlations = 1.0 should not be sampled)
    np.fill_diagonal(abs_corr, 0)
    # Zero out correlations below threshold
    abs_corr[abs_corr < min_corr_threshold] = 0
    print("abs_corr:", abs_corr)
    
    # Check if we have any valid correlations left
    if abs_corr.sum() == 0:
        print("Warning: No correlations above threshold found. Using uniform sampling.")
        abs_corr = np.ones_like(abs_corr)
        np.fill_diagonal(abs_corr, 0)
    
    # Apply softmax with temperature to get probabilities
    probs = softmax(abs_corr.flatten() / tau)
    probs = probs.reshape(abs_corr.shape)
    
    print("Min prob:", probs.min(), "Max prob:", probs.max(), "Sum:", probs.sum(), "pairs.shape:", probs.shape)
    
    # Convert to list of (i,j) pairs with their probabilities
    n_cols = len(df.columns)
    pairs = []
    pair_probs = []
    for i in range(n_cols):
        for j in range(n_cols):
            if i != j and probs[i,j] > 0:
                pairs.append((i,j))
                pair_probs.append(probs[i,j])
    pair_probs = np.array(pair_probs) / sum(pair_probs)
    
    # Pre-compute quantile boundaries for numerical columns
    quantile_bounds = {}
    for col in df.columns:
        if df[col].dtype != 'object' and len(df[col].unique()) > 15:
            # Create quantile boundaries for numerical columns
            quantile_bounds[col] = pd.qcut(df[col], Q, retbins=True, duplicates='drop')[1]
    
    # Type III setup. Kept entirely outside the loop when fdset is None so the
    # random() call sequence below is unchanged from the original.
    fd_rng = None
    fd_list = []
    if fdset is not None:
        fd_list = list(fdset)
        fd_rng = random.Random(42)
        tp = type_proportions or {"type1": 0.4, "type2": 0.3, "type3": 0.3}
        t1, t2, t3 = float(tp.get("type1", 0)), float(tp.get("type2", 0)), float(tp.get("type3", 0))
        total = t1 + t2 + t3
        if total <= 0:
            raise ValueError("type_proportions must sum to something positive")
        t1, t2, t3 = t1 / total, t2 / total, t3 / total
        n_type3 = n_type3_skipped = 0

    # Column orders come from their own RNG so the perturbation draws below
    # consume exactly the same stream as they do in "table" mode.
    order_rng = random.Random(1234)
    dtypes = df.dtypes.to_dict()
    decimals = {c: _float_decimals(df[c]) for c in df.columns if df[c].dtype.kind == "f"}

    def shuffled():
        order = list(df.columns)
        order_rng.shuffle(order)
        return order

    data = []
    for idx, row in df.iterrows():
        if fdset is not None:
            # Three-way choice, drawn from a dedicated RNG so Type I/II keep
            # their own stream.
            u = fd_rng.random()
            if u < t3 and fd_list:
                fd = fd_list[fd_rng.randrange(len(fd_list))]
                if pair_order == "random":
                    pair = make_fd_pair(row, fd, fdset, shuffled(), fd_rng,
                                        terminator=cell_terminator,
                                        dtypes=dtypes, reference=df)
                else:
                    pair = make_fd_pair(row, fd, fdset, df.columns, fd_rng,
                                        terminator=cell_terminator)
                if pair is not None:
                    data.append(pair)
                    n_type3 += 1
                    if idx % 1000 == 0:
                        print(f"Creating perturbed dataset: {idx} / {len(df)}")
                    continue
                n_type3_skipped += 1
            # fall through to Type I / Type II, re-normalised over what is left
            perturb_target_only = fd_rng.random() < (t1 / (t1 + t2) if (t1 + t2) > 0 else 1.0)
        else:
            # Decide whether to perturb target only or use correlation-based perturbation
            perturb_target_only = random.random() < perturb_target_prob
        
        if perturb_target_only:
            # Perturb only the target column
            perturbed_row = row.copy()
            
            # Apply same perturbation logic to target column
            if df[target].dtype == 'object' or len(df[target].unique()) <= 15:
                # Categorical perturbation
                current_value = row[target]
                other_values = df[target][df[target] != current_value].unique()
                if len(other_values) > 0:
                    perturbed_row[target] = np.random.choice(other_values)
            else:
                # Numerical perturbation - randomly select different quantile
                if target in quantile_bounds:
                    bounds = quantile_bounds[target]
                    actual_quantiles = len(bounds) - 1
                    
                    # Find current quantile
                    current_value = row[target]
                    current_quantile = None
                    for q in range(actual_quantiles):
                        if bounds[q] <= current_value <= bounds[q + 1]:
                            current_quantile = q
                            break
                    
                    # If we couldn't find the quantile (edge case), assign randomly
                    if current_quantile is None:
                        current_quantile = np.random.randint(0, actual_quantiles)
                    
                    # Randomly select a different quantile
                    other_quantiles = list(range(actual_quantiles))
                    if current_quantile in other_quantiles:
                        other_quantiles.remove(current_quantile)
                    
                    if len(other_quantiles) > 0:
                        new_quantile = np.random.choice(other_quantiles)
                        
                        # Get value range for new quantile
                        lower_bound = bounds[new_quantile]
                        upper_bound = bounds[new_quantile + 1]
                        
                        # Sample uniform value from new quantile range
                        new_value = np.random.uniform(lower_bound, upper_bound)
                        # Round to reasonable precision to avoid tokenization issues
                        if isinstance(new_value, (int, np.integer)):
                            perturbed_row[target] = int(new_value)
                        else:
                            perturbed_row[target] = round(float(new_value), 6)

            if pair_order == "random":
                order = shuffled()
                # A target drawn first would leave nothing to condition on.
                if order[0] == target:
                    order[0], order[1] = order[1], order[0]
                data.append(_span_pair(row, perturbed_row, order, [target],
                                       dtypes, decimals, cell_terminator))
                if idx % 1000 == 0:
                    print(f"Creating perturbed dataset: {idx} / {len(df)}")
                continue

            # For target perturbation, split before target column
            target_idx = df.columns.get_loc(target)
            prompt_cols = df.columns[:target_idx]
            # The completion CONTINUES the row, so the separator between the
            # last prompt field and the first completion field has to exist.
            # Without it TRL concatenates "grade is B" + "tot_cred is 75" into
            # "grade is Btot_cred is 75" -- and that is what the model was
            # trained on. It learned to run a value straight into the next
            # column name, which is why generated rows came back with a field
            # like ", is Pol. Sci." or "ismester is Spring": the column name is
            # fused away, the parser cannot find it, and the row is discarded.
            # Type III never had this because its prompt already ends with the
            # column name ("budget is") and its completion is just the value.
            #
            # The comma belongs to the prompt and the space to the completion.
            # "grade is B," + " tot_cred is 75" tokenizes IDENTICALLY to the
            # real row; "grade is B, " + "tot_cred is 75" inserts a stray space
            # token instead.
            _prefix = ", ".join([f"{col} is {row[col]}" for col in prompt_cols])
            prompt_str = f"{_prefix}," if _prefix else ""
            _sep = " " if _prefix else ""

            # Create chosen string (target with real value)
            chosen_str = f"{_sep}{target} is {row[target]}"
            
            # Create rejected string (target with perturbed value)
            val = perturbed_row[target]
            # Handle potential NaN/inf values (only for numeric types)
            if pd.isna(val) or (isinstance(val, (int, float, np.number)) and np.isinf(val)):
                val = row[target]  # Fall back to original value
            
            # Format numeric values to prevent very long decimals
            if isinstance(val, (float, np.floating)):
                val = round(float(val), 4)
                if val == int(val):
                    val = int(val)
            elif isinstance(val, (int, np.integer)):
                val = int(val)
            
            rejected_str = f"{_sep}{target} is {val}"
            
        else:
            # Use existing correlation-based perturbation logic
            # Step 3: Sample column pairs
            chosen_pairs = []
            # Always pick one pair
            pair_idx = np.random.choice(len(pairs), p=pair_probs)
            chosen_pairs.append(pairs[pair_idx])
            # Additional pair with probability p
            if random.random() < p:
                pair_idx = np.random.choice(len(pairs), p=pair_probs)
                chosen_pairs.append(pairs[pair_idx])
            
            if pair_order == "random":
                order = shuffled()
                current_columns = df.columns.tolist()
            # If shuffle is True, create shuffled column order
            elif shuffle:
                # Get unique column names involved in chosen pairs
                involved_cols = set()
                for i, j in chosen_pairs:
                    involved_cols.add(df.columns[i])
                    involved_cols.add(df.columns[j])
                involved_cols = list(involved_cols)
                
                # Create shuffled column order for all columns
                shuffled_columns = df.columns.tolist()
                np.random.shuffle(shuffled_columns)
                
                # Create mapping from original to shuffled indices
                original_to_shuffled = {col: shuffled_columns.index(col) for col in df.columns}
                
                # Update chosen pairs to use shuffled indices
                shuffled_pairs = []
                for i, j in chosen_pairs:
                    orig_col_i = df.columns[i]
                    orig_col_j = df.columns[j]
                    shuffled_i = original_to_shuffled[orig_col_i]
                    shuffled_j = original_to_shuffled[orig_col_j]
                    shuffled_pairs.append((shuffled_i, shuffled_j))
                chosen_pairs = shuffled_pairs
                
                # Use shuffled column order for this row
                current_columns = shuffled_columns
            else:
                current_columns = df.columns.tolist()
            
            # Step 4: Perturb chosen pairs
            perturbed_row = row.copy()
            perturbed_cols = []
            for i, j in chosen_pairs:
                col_i = current_columns[i]
                col_j = current_columns[j]

                # Perturb whichever column comes LATER in the original column
                # order. Pairs are drawn in both directions, but the prompt is
                # always split at min(original index)+1 and rebuilt from the
                # CLEAN row -- so perturbing the earlier column buries the
                # damage inside the prompt, where it is overwritten, and chosen
                # and rejected come out byte-identical. That silently wasted
                # ~48% of Type II pairs (192 of 400 measured on wilt), each
                # contributing a constant loss with zero gradient.
                # In "random" mode "later" means later in this pair's own
                # order, which also puts the correlated partner in the prompt.
                position = order.index if pair_order == "random" else df.columns.get_loc
                if position(col_i) > position(col_j):
                    to_perturb_col = col_i
                else:
                    to_perturb_col = col_j
                perturbed_cols.append(to_perturb_col)

                if df[to_perturb_col].dtype == 'object' or len(df[to_perturb_col].unique()) <= 15:
                    # Categorical perturbation
                    current_value = row[to_perturb_col]
                    other_values = df[to_perturb_col][df[to_perturb_col] != current_value].unique()
                    # A constant column has nothing to swap to. Type I already
                    # guards this; Type II did not, so business_licenses --
                    # where addressed_license is always 'Yes' and licensetype
                    # always 'Rental' -- crashed with "'a' cannot be empty".
                    # Leave the column alone; a pair that ends up unperturbed is
                    # caught by the degenerate-pair report below.
                    if len(other_values) > 0:
                        perturbed_row[to_perturb_col] = np.random.choice(other_values)
                else:
                    # Numerical perturbation - randomly select different quantile
                    bounds = quantile_bounds[to_perturb_col]
                    actual_quantiles = len(bounds) - 1
                    
                    # Find current quantile
                    current_value = row[to_perturb_col]
                    current_quantile = None
                    for q in range(actual_quantiles):
                        if bounds[q] <= current_value <= bounds[q + 1]:
                            current_quantile = q
                            break
                    
                    # If we couldn't find the quantile (edge case), assign randomly
                    if current_quantile is None:
                        current_quantile = np.random.randint(0, actual_quantiles)
                    
                    # Randomly select a different quantile
                    other_quantiles = list(range(actual_quantiles))
                    if current_quantile in other_quantiles:
                        other_quantiles.remove(current_quantile)
                    new_quantile = np.random.choice(other_quantiles)
                    
                    # Get value range for new quantile
                    lower_bound = bounds[new_quantile]
                    upper_bound = bounds[new_quantile + 1]
                    
                    # Sample uniform value from new quantile range
                    new_value = np.random.uniform(lower_bound, upper_bound)
                    # Round to reasonable precision to avoid tokenization issues
                    if isinstance(new_value, (int, np.integer)):
                        perturbed_row[to_perturb_col] = int(new_value)
                    else:
                        perturbed_row[to_perturb_col] = round(float(new_value), 6)

            if pair_order == "random":
                data.append(_span_pair(row, perturbed_row, order, perturbed_cols,
                                       dtypes, decimals, cell_terminator))
                if idx % 1000 == 0:
                    print(f"Creating perturbed dataset: {idx} / {len(df)}")
                continue

            # Create dataset entry once per row (outside the perturbation loop)
            # Use the minimum perturbation index to determine split point
            # + 1 becuase we want to include the non-perturbed column in prompt.
            # Use original column order for determining split point
            if shuffle:
                # Map back to original column indices for split point calculation
                original_pairs = []
                for i, j in chosen_pairs:
                    shuffled_col_i = current_columns[i]
                    shuffled_col_j = current_columns[j]
                    orig_i = df.columns.get_loc(shuffled_col_i)
                    orig_j = df.columns.get_loc(shuffled_col_j)
                    original_pairs.append((orig_i, orig_j))
                min_perturbed_idx = min([min(i,j) for i,j in original_pairs]) + 1
            else:
                min_perturbed_idx = min([min(i,j) for i,j in chosen_pairs]) + 1
            
            prompt_cols = df.columns[:min_perturbed_idx]
            # Same separator fix as the target-perturbation branch above.
            _prefix = ", ".join([f"{col} is {row[col]}" for col in prompt_cols])
            prompt_str = f"{_prefix}," if _prefix else ""
            _sep = " " if _prefix else ""

            # Create chosen string (remaining columns with real values)
            chosen_cols = df.columns[min_perturbed_idx:]
            chosen_parts = []
            for col in chosen_cols:
                val = row[col]
                # Format numeric values to prevent very long decimals
                if isinstance(val, (float, np.floating)):
                    val = round(float(val), 4)
                    if val == int(val):
                        val = int(val)
                elif isinstance(val, (int, np.integer)):
                    val = int(val)
                chosen_parts.append(f"{col} is {val}")
            chosen_str = _sep + ", ".join(chosen_parts)
            
            # Create rejected string (remaining columns with perturbed values)
            # Format values properly to avoid tokenization issues
            rejected_parts = []
            for col in chosen_cols:
                val = perturbed_row[col]
                # Handle potential NaN/inf values (only for numeric types)
                if pd.isna(val) or (isinstance(val, (int, float, np.number)) and np.isinf(val)):
                    val = row[col]  # Fall back to original value
                
                # Format numeric values to prevent very long decimals
                if isinstance(val, (float, np.floating)):
                    # Limit to 4 decimal places for floating point numbers
                    val = round(float(val), 4)
                    # Convert to int if it's effectively a whole number
                    if val == int(val):
                        val = int(val)
                elif isinstance(val, (int, np.integer)):
                    val = int(val)
                
                # Additional validation for problematic values
                val_str = str(val)
                if len(val_str) > 50:  # Very long string representation
                    print(f"WARNING: Very long value in {col}: {val_str[:50]}...")
                    val = row[col]  # Fall back to original
                    if isinstance(val, (float, np.floating)):
                        val = round(float(val), 4)
                
                rejected_parts.append(f"{col} is {val}")
            rejected_str = _sep + ", ".join(rejected_parts)

        data.append({
            "prompt": prompt_str,
            "chosen": chosen_str,
            "rejected": rejected_str,
            # Type I and Type II completions both run to the end of the row, so
            # the EOS TRL appends lands where a row genuinely ends. Empty suffix
            # means "leave the tokenization alone". Present on every row so the
            # Dataset schema stays rectangular.
            "completion_suffix": "",
        })
        
        if idx % 1000 == 0:
            print(f"Creating perturbed dataset: {idx} / {len(df)}")
        
    if fdset is not None:
        # Report what was actually built. A row whose determinant is unseen
        # falls through to Type I, so a run configured for 100% Type III is not
        # literally 100% -- business_licenses skipped 886 rows. Print the
        # realised share rather than the requested one.
        realised = n_type3 / len(data) if data else 0.0
        print(f"Type III pairs: {n_type3} built, {n_type3_skipped} skipped "
              f"(unseen determinant or single-value domain)")
        print(f"Realised mix: type3 {realised:.1%} of {len(data):,} pairs "
              f"(requested {t3:.1%}); terminator={cell_terminator!r}")

    dataset = Dataset.from_pandas(pd.DataFrame(data))

    # The raw text is the first thing to read when a run goes wrong; the
    # separator and tot_cred bugs were both visible here in minutes.
    print(f"pair_order={pair_order}; first pairs as the trainer will see them:")
    for d in data[:3]:
        print(f"  prompt  : {d['prompt']!r}\n  chosen  : {d['chosen'] + d['completion_suffix']!r}\n"
              f"  rejected: {d['rejected'] + d['completion_suffix']!r}")

    # A pair whose two sides are identical teaches nothing: it contributes a
    # constant -logsigmoid(0) with zero gradient. Report rather than hide it.
    degenerate = sum(1 for d in data if d["chosen"] == d["rejected"])
    if degenerate:
        print(f"WARNING: {degenerate}/{len(data)} pairs are degenerate "
              f"(chosen == rejected, {100*degenerate/len(data):.1f}%)")
    else:
        print(f"All {len(data)} pairs have distinct chosen/rejected")

    return dataset

def onpolicy_dataset(args, fdset, train):
    """Pairs from the model's own FD violations; see onpolicy_pairs.py."""
    import glob
    from onpolicy_pairs import build_onpolicy_pairs
    if fdset is None:
        raise ValueError("--onpolicy_samples needs --fd_config: the pairs are FD corrections")
    paths = sorted({p for pat in args.onpolicy_samples.split(",") for p in glob.glob(pat.strip())})
    if not paths:
        raise FileNotFoundError(f"--onpolicy_samples matched no files: {args.onpolicy_samples}")
    exclude = [x for x in (args.onpolicy_exclude_fds or "").split(",") if x]
    pairs, stats = build_onpolicy_pairs(paths, fdset, train, exclude_fds=exclude)
    print(f"on-policy pairs from {len(paths)} sample file(s): {paths}")
    print(f"  excluded FDs: {exclude or 'none'}")
    for k in sorted(stats):
        print(f"  {k}: {stats[k]}")
    if not pairs:
        raise RuntimeError("no on-policy pairs were built; nothing to train on")
    for d in pairs[:3]:
        print(f"  prompt  : ...{d['prompt'][-120:]!r}\n  chosen  : {d['chosen'][:100]!r}\n"
              f"  rejected: {d['rejected'][:100]!r}")
    return Dataset.from_pandas(pd.DataFrame(pairs))


def main(args):
    # Set environment variable
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    # Load and prepare data
    data_name = args.data_path.split('/')[-1].split('.')[0]
    data = pd.read_csv(args.data_path)
    
    # NOTE: the fallback seed here is 42+test_idx while pretrain.py uses 42.
    # For any test_idx > 0 on a dataset without SOURCE_LABEL, this stage sees a
    # different split than pretraining did. Preserved rather than silently
    # changed; every prepared dataset bakes SOURCE_LABEL in, so this path is
    # only reachable for legacy CSVs.
    train, test = load_split(args.data_path, random_state=42 + args.test_idx)
    target_column = train.columns[-1]
    cond_col = train.columns[0]
    original_N = len(train)
    print("Data dimensions:", train.shape, test.shape)

    # SMOTE data augmentation
    N_aug = args.N_aug
    if N_aug == -114514:
        N_aug = suggest_synthetic_count(train)
        print(f"Suggesting {N_aug} synthetic samples for data augmentation using dynamic strategy")
    elif N_aug < 0:
        ratio = abs(N_aug)
        N_aug = len(train) * ratio
        print(f"Suggesting {N_aug} synthetic samples for data augmentation which is {ratio} times of the training set")
        
    assert N_aug >= 0, "N_aug must be non-negative"
        
    if N_aug > 0:
            # Identify integer columns for proper type handling
        integer_columns = []
        for col in train.columns:
            if train[col].dtype in ['int64', 'int32', 'int16', 'int8']:
                integer_columns.append(col)
        
        # Generate synthetic samples
        print("train missing rows:", train.isnull().sum())
        
        synthetic_train = generate_smote_synthetic(
                train, 
                n_samples=N_aug, 
                integer_columns=integer_columns,
                random_state=42 + args.test_idx
            )
            
        # Concatenate original and synthetic data
        print("synthetic_train missing rows:", synthetic_train.isnull().sum())
        n_before = len(train)
        train = pd.concat([train, synthetic_train], ignore_index=True)
        print(f"Training set augmented from {n_before} to {len(train)} samples")

    # Calculate max sequence length
    tokenizer = AutoTokenizer.from_pretrained(args.llm)
    max_seq_len = calculate_max_seq_len(train, tokenizer)
    print("max_seq_len:", max_seq_len)

    # load a trained GReaT model
    # FDGReaT, not GReaT: the synthetic data written at the end of this script
    # goes through its parser, which can read a value containing a comma.
    # Plain GReaT truncates such a value at the first comma.
    great_model_before_rl = FDGReaT(
        llm=args.llm,
        max_length=max_seq_len
    )
    print(f"Loading checkpoint from {args.checkpoint_path}")
    great_model_before_rl.load_from_dir(args.checkpoint_path)
    great_model_before_rl.model = AutoModelForCausalLM.from_pretrained(args.base_model_path)
    great_model_before_rl._update_column_information(train)
    great_model_before_rl._update_conditional_information(train, cond_col)
    great_model_before_rl.multi_value_columns = comma_columns(train)
    if great_model_before_rl.multi_value_columns:
        print(f"multi-value columns (contain ','): "
              f"{sorted(great_model_before_rl.multi_value_columns)}")
    
    # Create initial perturbed dataset
    if args.dpo_data == 0:
        print(f"Creating perturbed dataset with split ratio {args.split_ratio}")
        fdset = None
        type_proportions = None
        # Initialised here, not inside the branch: create_perturbed_dataset is
        # called unconditionally below, so a run without --fd_config raised
        # UnboundLocalError (jobs 37867, 37871). Unused when fdset is None.
        cell_terminator = args.cell_terminator or ","
        if args.fd_config:
            import yaml
            with open(args.fd_config) as f:
                fd_cfg = yaml.safe_load(f)
            fdset = FDSet.from_config(fd_cfg).fit(train)
            sampling_cfg = fd_cfg.get("sampling") or {}
            type_proportions = sampling_cfg.get("type_proportions")
            cell_terminator = sampling_cfg.get("cell_terminator", ",")
            # The CLI wins: it carries the dpo_variants entry that run_id names,
            # so two arms of an experiment differ by run_id alone.
            if args.type_proportions:
                import json as _json
                type_proportions = _json.loads(args.type_proportions)
            if args.cell_terminator is not None:
                cell_terminator = args.cell_terminator
            print(f"FD-aware DPO: {len(fdset)} FD(s), "
                  f"type_proportions={type_proportions}, "
                  f"cell_terminator={cell_terminator!r}")
        if args.onpolicy_samples:
            dataset = onpolicy_dataset(args, fdset, train)
        else:
            dataset = create_perturbed_dataset(train, target_column, args.split_ratio, args.shuffle==1,
                                               perturb_target_prob=args.perturb_target_prob,
                                               fdset=fdset, type_proportions=type_proportions,
                                               cell_terminator=cell_terminator,
                                               pair_order=args.pair_order)
        
        # Apply class balancing if minor_to_major_ratio is specified
        if args.minor_to_major_ratio != -1:
            print(f"Applying class balancing with minor_to_major_ratio: {args.minor_to_major_ratio}")
            
            # Determine majority class from training data
            target_counts = train[target_column].value_counts()
            majority_class = target_counts.index[0]  # Most frequent class
            minority_classes = target_counts.index[1:].tolist()  # All other classes
            
            print(f"Majority class: {majority_class} (count: {target_counts[majority_class]})")
            print(f"Minority classes: {minority_classes} (counts: {[target_counts[cls] for cls in minority_classes]})")
            
            # Create mapping from dataset index to original target class
            # Since dataset is created row by row from train, indices match
            target_mapping = train[target_column].tolist()
            
            # Separate majority and minority samples from dataset
            majority_indices = []
            minority_indices = []
            
            for idx, target_val in enumerate(target_mapping):
                if target_val == majority_class:
                    majority_indices.append(idx)
                else:
                    minority_indices.append(idx)
            
            print(f"Dataset distribution - Majority: {len(majority_indices)}, Minority: {len(minority_indices)}")
            
            # Calculate how many majority samples to keep
            total_minority = len(minority_indices)
            desired_majority = int(total_minority / args.minor_to_major_ratio)
            
            if desired_majority < len(majority_indices):
                print(f"Downsampling majority class from {len(majority_indices)} to {desired_majority} samples")
                
                # Randomly sample majority indices
                import random
                random.seed(42 + args.test_idx)
                sampled_majority_indices = random.sample(majority_indices, desired_majority)
                
                # Combine minority and downsampled majority indices
                balanced_indices = minority_indices + sampled_majority_indices
                
                # Create balanced dataset
                balanced_data = []
                for idx in balanced_indices:
                    balanced_data.append(dataset[idx])
                
                # Shuffle the balanced dataset
                random.shuffle(balanced_data)
                
                # Convert back to Dataset
                dataset = Dataset.from_list(balanced_data)
                
                print(f"Balanced dataset created with {len(dataset)} samples")
                print(f"Final ratio - Minority: {len(minority_indices)}, Majority: {len(sampled_majority_indices)}")
            else:
                print(f"No downsampling needed. Majority class already has {len(majority_indices)} <= {desired_majority} samples")
    
    # Combine datasets
    if args.dpo_data == 0:
        dpo_dataset = dataset
    else:
        raise ValueError(f"Invalid value for dpo_data: {args.dpo_data}")
    
    # Split into train and test
    print(f"Splitting dataset into train and test with ratio {args.test_train_ratio}")
    # Seeded: without it, which pairs trained and which were held out differed
    # on every run and could not be recovered afterwards.
    train_dataset, test_dataset = dpo_dataset.train_test_split(
        test_size=args.test_train_ratio, seed=42
    ).values()
    
    # Initialize tokenizer and models
    print(f"Initializing tokenizer and models for DPO training")
    tokenizer = AutoTokenizer.from_pretrained(args.llm)
    tokenizer.pad_token = tokenizer.eos_token
    
    model = AutoModelForCausalLM.from_pretrained(args.base_model_path)
    model_ref = AutoModelForCausalLM.from_pretrained(args.base_model_path)
    
    # Configure DPO training with disabled shuffling for debugging
    training_args = DPOConfig(
        beta=args.beta,
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        logging_steps=10,  # More frequent logging
        # Checkpointing exists to survive a crash -- node failures have killed
        # runs here after 1h41m. But every checkpoint is a full 1.4GB copy of
        # the model, and save_steps=100 with no save_total_limit wrote 54 of
        # them on business_licenses: 76GB, against 475MB for the final model
        # anyone actually uses. Across three datasets that was 141GB, 85% of
        # the disk allocation, and enough to block the next DPO run.
        #
        # Keep exactly one checkpoint, refreshed every 1000 steps. The limit is
        # what makes this bounded: raising the interval alone still scales with
        # run length, while save_total_limit caps disk no matter how long
        # training goes.
        save_steps=args.save_steps,
        save_total_limit=args.save_total_limit,
        # NLL on the chosen completion (RPO). None keeps plain DPO, as every
        # run before on-policy pairs used.
        rpo_alpha=args.rpo_alpha,
        # learning_rate=5e-5,  # Add proper DPO learning rate (10-100x smaller than SFT)
        # lr_scheduler_type="cosine",  # Add learning rate scheduler
        # warmup_ratio=0.1,  # Add warmup for stable training
        # max_grad_norm=0.3,  # Add gradient clipping for stability
    )
    
    # Initialize and train DPO trainer
    dpo_trainer = DPOPositiveTrainer(
        model,
        model_ref,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=test_dataset,
        tokenizer=tokenizer,
        lambda_reg=args.lambda_reg
    )
    
    # Train and save model.
    # resume_from_checkpoint makes the saved checkpoint worth its disk: without
    # it the script had save_steps=100 "in case of crash" but no way to resume
    # from what it saved, so a crashed run was always restarted from scratch.
    resume = args.resume_from_checkpoint or None
    if resume:
        print(f"Resuming DPO from {resume}")
    dpo_trainer.train(resume_from_checkpoint=resume)
    dpo_trainer.save_model()
    
    # Load fine tuned model in GReaT
    # Generate new synthetic data
    #model = AutoModelForCausalLM.from_pretrained(args.output_dir)
    if args.skip_final_sample:
        # Nothing reads this file: evaluate_fd.py draws its own samples. On
        # BRFSS it cost 32 of the 136 minutes of a DPO job.
        print("Skipping the final sample.csv (--skip_final_sample)")
        return
    great_model_before_rl.model = model
    new_synthetic_data = great_model_before_rl.sample(
        n_samples=original_N,
        max_length=max_seq_len
    )
    
    # Save final synthetic data
    os.makedirs(args.synth_data_dir, exist_ok=True)
    # "sample.csv", matching the pretrain stage -- the run directory already
    # records the dataset and run.
    sample_path = os.path.join(args.synth_data_dir, "sample.csv")
    new_synthetic_data.to_csv(sample_path, index=False)
    print(f"Synthetic data after DPO training saved to: {sample_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='DPO Training Script')
    
    # Data parameters
    parser.add_argument('--data_path', type=str, required=True, help='Path to training data CSV')
    parser.add_argument('--test_idx', type=int, default=0, help='Test index for file naming')
    parser.add_argument('--synth_data_dir', type=str, required=True, help='Directory to save synthetic data')
    
    # Model parameters
    parser.add_argument('--llm', type=str, default='gpt2', help='Base language model to use') # checkpoint_path
    parser.add_argument('--checkpoint_path', type=str, required=True, help='Path to trained GReaT model checkpoint')
    parser.add_argument('--base_model_path', type=str, required=True, help='Path to base model')
    parser.add_argument('--output_dir', type=str, required=True, help='Output directory for trained model')
    
    # Training parameters
    parser.add_argument('--split_ratio', type=float, default=1, help='Split ratio for perturbed dataset')
    parser.add_argument('--shuffle', type=int, default=0, help='Shuffle the dataset rows or not.')
    parser.add_argument('--syn_to_train_ratio', type=int, default=20, help='Synthetic to training data ratio')
    parser.add_argument('--test_train_ratio', type=float, default=0.2, help='Train/test split ratio')
    parser.add_argument('--beta', type=float, default=0.1, help='Beta parameter for DPO training')
    parser.add_argument('--epochs', type=int, default=3, help='Number of training epochs')
    parser.add_argument('--lambda_reg', type=float, default=0.1, help='Lambda regularization parameter')
    parser.add_argument('--dpo_data', type=int, default=2, help='Mode for using real / synthetic data in DPO training: 0 is real, 1 is synthetic corrected, 2 is both.')
    parser.add_argument('--N_aug', type=int, default=0,
                        help='Number of SMOTE synthetic samples to generate for '
                             'data augmentation. 0 disables it (the default, and '
                             'what scripts/config.py resolves to). A negative '
                             'value is a MULTIPLE of the training-split size, so '
                             '-1 augments by 1x -- which is why it is not the '
                             'default.')
    parser.add_argument('--perturb_target_prob', type=float, default=0.5, 
                        help='Probability of perturbing only target column vs correlation-based perturbation')
    parser.add_argument('--minor_to_major_ratio', type=float, default=-1, 
                        help='Ratio of minority to majority class in dataset. If -1, no balancing is applied')
    
    # Other parameters
    parser.add_argument('--max_seq_len', type=int, required=True, help='Maximum sequence length')
    
    # Add new model type argument
    parser.add_argument('--save_steps', type=int, default=1000,
                        help='Steps between checkpoint saves. Each checkpoint is a '
                             'full model copy (~1.4GB for gpt2).')
    parser.add_argument('--save_total_limit', type=int, default=1,
                        help='How many checkpoints to keep. 1 means the newest '
                             'replaces the previous, so disk stays bounded '
                             'regardless of run length.')
    parser.add_argument('--resume_from_checkpoint', type=str, default=None,
                        help='Path to a checkpoint directory to resume from, or '
                             '"True" to pick up the latest in output_dir.')
    parser.add_argument('--fd_config', type=str, default=None,
                        help='datasets/<name>/dataset.yaml. When given, Type III '
                             'FD-targeted preference pairs are mixed in per '
                             'sampling.type_proportions. Absent, behaviour is '
                             'exactly as before, RNG stream included.')
    parser.add_argument('--type_proportions', type=str, default=None,
                        help='JSON overriding sampling.type_proportions, e.g. '
                             '\'{"type1":0,"type2":0,"type3":1.0}\'. Supplied by '
                             'scripts/config.py from the dpo_variants entry named '
                             'by run_id, so the run directory name is the recipe.')
    parser.add_argument('--cell_terminator', type=str, default=None,
                        help='What a Type III completion ends with instead of the '
                             'EOS token TRL appends. Default "," -- see make_fd_pair.')
    parser.add_argument('--pair_order', type=str, default='random', choices=['random', 'table'],
                        help='"random": each pair in its own shuffled column order, '
                             'completion scoped to the perturbed cell. "table": the '
                             'original fixed-order pairs, byte for byte. See '
                             'create_perturbed_dataset.')
    parser.add_argument('--model_type', type=str, default='xgboost', choices=['xgboost', 'decision_tree'],
                      help='Type of model to use for training (xgboost or decision_tree)')
    
    parser.add_argument('--onpolicy_samples', type=str, default=None,
                        help='Comma-separated globs of *_raw.jsonl.gz files the '
                             'PRETRAINED model generated. When given, the pairs '
                             'are its own FD violations corrected (onpolicy_pairs.py) '
                             'instead of Type I/II/III perturbations.')
    parser.add_argument('--onpolicy_exclude_fds', type=str, default=None,
                        help='Comma-separated FD ids never used as a pair source.')
    parser.add_argument('--rpo_alpha', type=float, default=None,
                        help='Weight of an NLL term on the chosen completion '
                             '(TRL DPOConfig.rpo_alpha). Unset: plain DPO.')
    parser.add_argument('--skip_final_sample', action='store_true',
                        help='Do not generate sample.csv after training; '
                             'evaluate_fd.py samples on its own.')
    args = parser.parse_args()
    
    main(args)