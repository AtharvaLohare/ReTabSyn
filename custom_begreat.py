"""GReaT subclass with instrumented sampling.

The original ReTabSyn pretrain.py imported `from custom_begreat import
CustomGReaT`; this restores the slot the repo already expects.

`GReaT._legacy_sample` discards malformed rows at four points inside its
generation loop and returns only the survivors, so a caller cannot tell how
many rows were thrown away or why. That makes "malformed rows are counted
separately, never silently dropped" impossible to satisfy by wrapping the
parent -- the information is gone by the time it returns.

`FDGReaT._legacy_sample` is the parent's loop with a counter at each discard
point. It is a drop-in replacement: with return_stats=False (the default) it
returns exactly what the parent returns.
"""

import typing as tp

import pandas as pd
import torch
from tqdm import tqdm

from be_great.great import GReaT, bcolors
from be_great.great_utils import _convert_tokens_to_text


def _field_column(fragment: str, columns: tp.List[str]) -> tp.Optional[str]:
    """The column a fragment declares, or None if it declares none."""
    head = fragment.strip().split(" is ", 1)[0]
    return head if head in columns else None


def convert_text_to_tabular_data(
    text: tp.List[str], columns: tp.List[str],
    multi_value_columns: tp.Optional[tp.Iterable[str]] = None,
) -> pd.DataFrame:
    """be_great's _convert_text_to_tabular_data, able to read commas in values.

    A row serialises as "col is val, col is val, ..." and upstream parses it
    back by splitting on ",". A value that contains one is indistinguishable
    from a field boundary, so university's days="F,M,W" came back as "F" --
    silently, in every generated row, which is why its days column sat at 0.91
    TV distance in every run.

    Given the columns whose values may hold a comma, a fragment is re-joined to
    the previous field when BOTH hold:

      * that field's column is one of them, and
      * the fragment has no leading space.

    The serialiser separates fields with ", " while a comma inside a value
    carries none, so the space distinguishes them. Both tests are needed:
    without the second, junk emitted after such a column ("days is W, GARBAGE")
    would be absorbed into the value rather than dropped as it is today.

    Left None, parsing is byte-for-byte upstream's, which is what every dataset
    without commas in its values gets.

    Known limit: a value containing ", " with the space cannot be told from a
    field boundary, and falls back to upstream's truncating behaviour rather
    than to absorbing junk.

    This lives here rather than as an edit to vendor/be_great because vendor/
    is a gitignored symlink into site-packages -- a change there is invisible
    to git and lost whenever the environment is rebuilt.
    """
    generated = []
    multi_value = set(multi_value_columns or ())

    for t in text:
        fragments = t.split(",")

        if multi_value:
            merged: tp.List[str] = []
            for frag in fragments:
                if _field_column(frag, columns) is not None:
                    merged.append(frag)
                elif (
                    merged
                    and frag[:1]
                    and not frag[0].isspace()
                    and _field_column(merged[-1], columns) in multi_value
                ):
                    merged[-1] += "," + frag
            fragments = merged

        td = dict.fromkeys(columns, "placeholder")
        for f in fragments:
            values = f.strip().split(" is ", 1)
            if values[0] in columns and td[values[0]] == "placeholder":
                try:
                    td[values[0]] = values[1]
                except IndexError:
                    pass
        generated.append(td)

    df_gen = pd.DataFrame(generated)
    df_gen.replace("None", None, inplace=True)
    return df_gen


class FDGReaT(GReaT):
    #: Columns whose values may contain a comma. Set by the caller from the
    #: training frame (see `multi_value_columns`); left unset, parsing behaves
    #: exactly as upstream. Without it a value like "F,M,W" parses back as "F".
    multi_value_columns = None

    def _legacy_sample(
        self,
        n_samples: int,
        start_col: tp.Optional[str] = "",
        start_col_dist: tp.Optional[tp.Union[dict, list]] = None,
        temperature: float = 0.7,
        k: int = 100,
        max_length: int = 100,
        drop_nan: bool = False,
        device: str = "cuda",
        return_stats: bool = False,
        return_text: bool = False,
    ):
        """As GReaT._legacy_sample, but tallies every discard reason.

        With return_stats=True returns (df, stats) where stats records how many
        rows were generated and how many were dropped by each filter.
        malformed_rate = 1 - kept / generated_total.

        stats also carries missing_by_column (for rows discarded as incomplete,
        how often each column was the one absent) and ended_without_eos (rows
        that ran to max_length rather than being ended by the model).

        With return_text=True as well, stats["raw_rows"] holds every generated
        row as the model wrote it: its text, whether the model ended it, and
        what became of it ("kept", "missing_column", "all_nan", "nan_flag",
        "bad_number", or "surplus" for a kept row beyond n_samples). The parsed
        DataFrame loses the column order and every discarded row, and both were
        needed to see that DPO had taught the model to stop after tot_cred.

        The rows returned are identical with or without either flag.
        """
        stats = {
            "generated_total": 0,
            "drop_placeholder": 0,
            "drop_all_nan": 0,
            "drop_nan_flag": 0,
            "drop_numeric_coercion": 0,
            "kept": 0,
            "batches": 0,
            "truncated_to_n_samples": 0,
            "missing_by_column": {},
            "ended_without_eos": 0,
        }
        raw_rows = [] if return_text else None
        eos_id = self.tokenizer.eos_token_id

        great_start = self._get_start_sampler(start_col, start_col_dist)
        self.model.to(device)
        dfs = []

        with tqdm(total=n_samples) as pbar:
            already_generated = 0
            _cnt = 0
            try:
                while n_samples > already_generated:
                    start_tokens = great_start.get_start_tokens(k)
                    start_tokens = torch.tensor(start_tokens).to(device)

                    tokens = self.model.generate(
                        input_ids=start_tokens,
                        max_length=max_length,
                        do_sample=True,
                        temperature=temperature,
                        pad_token_id=50256,
                    )

                    text_data = _convert_tokens_to_text(tokens, self.tokenizer)
                    df_gen = convert_text_to_tabular_data(
                        text_data, self.columns,
                        multi_value_columns=self.multi_value_columns,
                    )
                    stats["generated_total"] += len(df_gen)
                    stats["batches"] += 1

                    # The start prompt is left-padded with EOS and a finished
                    # row is right-padded with it, so only the generated part
                    # says whether the model ended the row itself.
                    ended = (tokens[:, start_tokens.shape[1]:] == eos_id).any(dim=1).tolist()
                    stats["ended_without_eos"] += sum(not e for e in ended)
                    status = pd.Series("kept", index=df_gen.index, dtype=object)

                    # Remove rows where we have not generated anything
                    before = len(df_gen)
                    missing = df_gen == "placeholder"
                    incomplete = missing.any(axis=1)
                    for col, n in missing[incomplete].sum().items():
                        if n:
                            stats["missing_by_column"][col] = (
                                stats["missing_by_column"].get(col, 0) + int(n))
                    status[incomplete] = "missing_column"
                    df_gen = df_gen[~incomplete]
                    stats["drop_placeholder"] += before - len(df_gen)

                    # Remove rows where all values are NaN
                    before = len(df_gen)
                    kept_idx = df_gen.index
                    df_gen = df_gen.dropna(how="all")
                    status[kept_idx.difference(df_gen.index)] = "all_nan"
                    stats["drop_all_nan"] += before - len(df_gen)

                    # Optional: Remove rows with any NaN values
                    if drop_nan:
                        before = len(df_gen)
                        kept_idx = df_gen.index
                        df_gen = df_gen.dropna()
                        status[kept_idx.difference(df_gen.index)] = "nan_flag"
                        stats["drop_nan_flag"] += before - len(df_gen)

                    # Remove rows with flawed numerical values but keep NaNs
                    before = len(df_gen)
                    kept_idx = df_gen.index
                    for i_num_cols in self.num_cols:
                        coerced_series = pd.to_numeric(
                            df_gen[i_num_cols], errors="coerce"
                        )
                        df_gen = df_gen[
                            coerced_series.notnull() | df_gen[i_num_cols].isna()
                        ]
                    status[kept_idx.difference(df_gen.index)] = "bad_number"
                    stats["drop_numeric_coercion"] += before - len(df_gen)

                    if raw_rows is not None:
                        for i, text in enumerate(text_data):
                            raw_rows.append({
                                "text": text,
                                "ended_with_eos": bool(ended[i]),
                                "status": status.iloc[i],
                                "missing": list(missing.columns[missing.iloc[i].to_numpy()]),
                            })

                    df_gen[self.num_cols] = df_gen[self.num_cols].astype(float)

                    dfs.append(df_gen)
                    already_generated += len(dfs[-1])
                    pbar.update(len(dfs[-1]))

                    _cnt += 1
                    if _cnt > 13 and already_generated == 0:
                        print(f"{bcolors.WARNING}Unable to generate samples after {_cnt} attempts.{bcolors.ENDC}")
                        raise Exception("Breaking the generation loop!")

            except Exception as e:
                print(f"{bcolors.FAIL}An error has occurred: {str(e)}{bcolors.ENDC}")
                print(f"{bcolors.WARNING}Consider fine-tuning for longer, or increasing max_length.{bcolors.ENDC}")

        # sum(len) rather than `if dfs`: a batch whose rows were ALL discarded
        # still appends an empty frame, so the guard below never fired for the
        # case it was written for -- a model that generates only malformed rows
        # returned an empty frame, and every metric downstream came out nan.
        if sum(len(d) for d in dfs):
            df_gen = pd.concat(dfs).reset_index(drop=True)
            stats["kept"] = int(len(df_gen))
            out = df_gen.head(n_samples)
            stats["truncated_to_n_samples"] = int(len(df_gen) - len(out))
        else:
            # GReaT's loop catches every exception and returns an empty frame, so
            # a CUDA OOM looks identical to a model that simply generated nothing.
            # Job 37146 sampled 0 rows that way and went on to compute violation
            # rates of nan, which would have been appended to all_runs.csv as if
            # they were results. Fail here instead.
            raise RuntimeError(
                "Sampling produced 0 usable rows. The generation loop swallows "
                "its own exceptions -- check the log above for the real cause "
                "(CUDA OOM is the common one)."
            )

        stats["malformed_rate"] = (
            1 - stats["kept"] / stats["generated_total"]
            if stats["generated_total"] else float("nan")
        )

        if raw_rows is not None:
            # Kept rows past n_samples were generated fine but cut by head().
            n_kept = 0
            for r in raw_rows:
                if r["status"] == "kept":
                    n_kept += 1
                    if n_kept > n_samples:
                        r["status"] = "surplus"
            stats["raw_rows"] = raw_rows

        return (out, stats) if return_stats else out


CustomGReaT = FDGReaT
