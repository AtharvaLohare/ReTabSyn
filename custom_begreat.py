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
from be_great.great_utils import (
    _convert_tokens_to_text,
    _convert_text_to_tabular_data,
)

class FDGReaT(GReaT):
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
    ):
        """As GReaT._legacy_sample, but tallies every discard reason.

        With return_stats=True returns (df, stats) where stats records how many
        rows were generated and how many were dropped by each filter.
        malformed_rate = 1 - kept / generated_total.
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
        }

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
                    df_gen = _convert_text_to_tabular_data(text_data, self.columns)
                    stats["generated_total"] += len(df_gen)
                    stats["batches"] += 1

                    # Remove rows where we have not generated anything
                    before = len(df_gen)
                    df_gen = df_gen[~(df_gen == "placeholder").any(axis=1)]
                    stats["drop_placeholder"] += before - len(df_gen)

                    # Remove rows where all values are NaN
                    before = len(df_gen)
                    df_gen = df_gen.dropna(how="all")
                    stats["drop_all_nan"] += before - len(df_gen)

                    # Optional: Remove rows with any NaN values
                    if drop_nan:
                        before = len(df_gen)
                        df_gen = df_gen.dropna()
                        stats["drop_nan_flag"] += before - len(df_gen)

                    # Remove rows with flawed numerical values but keep NaNs
                    before = len(df_gen)
                    for i_num_cols in self.num_cols:
                        coerced_series = pd.to_numeric(
                            df_gen[i_num_cols], errors="coerce"
                        )
                        df_gen = df_gen[
                            coerced_series.notnull() | df_gen[i_num_cols].isna()
                        ]
                    stats["drop_numeric_coercion"] += before - len(df_gen)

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

        if dfs:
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

        return (out, stats) if return_stats else out


CustomGReaT = FDGReaT
