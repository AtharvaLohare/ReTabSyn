import argparse
import os
import pandas as pd

from dataset_utils import comma_columns, load_split
import numpy as np
from sklearn.model_selection import train_test_split
from custom_begreat import FDGReaT

from transformers import AutoTokenizer
from smote import generate_smote_synthetic

from DPOUtils import calculate_max_seq_len, suggest_synthetic_count

def parse_args():
    parser = argparse.ArgumentParser(description='Pre-train GReaT model for tabular data generation')
    parser.add_argument('--llm_name', type=str, default='gpt2',
                        help='LLM model backbone')
    parser.add_argument('--efficient_finetuning', type=str, default="",
                        help='LLM efficient training method.')
    parser.add_argument('--data_path', type=str, required=True,
                        help='Path to input CSV file')
    parser.add_argument('--test_idx', type=int, default=0,
                        help='Test index for multiple runs')
    parser.add_argument('--num_sample', type=int, default=None,
                        help='Number of samples to use (None for all)')
    parser.add_argument('--duration', type=int, default=1000,
                        help='Training duration/epochs')
    parser.add_argument('--batch_size', type=int, default=32,
                        help='Batch size for training')
    parser.add_argument('--continue_training', action='store_true',
                        help='Continue training from checkpoint')
    parser.add_argument('--split_label', action='store_true',
                        help='Whether the input data contains split labels.')
    parser.add_argument('--resume_from_checkpoint', action='store_true',
                        help='Whether to resume from checkpoint.')
    parser.add_argument('--checkpoint_dir', type=str, default='checkpoints',
                        help='Directory for saving checkpoints')
    parser.add_argument('--n_synth', type=int, default=None,
                        help='How many synthetic rows to generate. Defaults to the '
                             'training-split size; set it to the full dataset row '
                             'count to match other generators.')
    parser.add_argument('--temperature', type=float, default=0.7,
                        help='Sampling temperature for generation. 0.7 is the '
                             'sampler default and writes sample.csv; any other value '
                             'writes sample_T<temp>.csv beside it, so regenerating '
                             'at a new temperature never overwrites an existing file. '
                             'Higher values spread probability toward rarer values: '
                             'at 0.7 the rare target classes come out at roughly half '
                             'their real frequency.')
    parser.add_argument('--experiment_dir', type=str, default='trainer_great',
                        help='Where HF Trainer writes its intermediate checkpoints. '
                             'Defaults to be_great\'s shared trainer_great/, which '
                             'accumulates checkpoints from every run of every dataset '
                             'into one unattributable directory; point it inside the '
                             'run directory instead.')
    parser.add_argument('--synth_data_dir', type=str, default='synth_data',
                        help='Directory for saving synthetic data')
    parser.add_argument('--save_steps', type=int, default=30000,
                        help='Steps between saving checkpoints')
    parser.add_argument('--N_aug', type=int, default=0,
                        help='Number of SMOTE synthetic samples to generate for '
                             'data augmentation. 0 disables it (the default, and '
                             'what scripts/config.py resolves to). A negative '
                             'value is a MULTIPLE of the training-split size, so '
                             '-1 augments by 1x -- which is why it is not the '
                             'default: a direct caller would silently train on '
                             'twice the rows.')
    parser.add_argument('--guided_sampling', action='store_true',
                        help='Whether to use guided sampling.')
    parser.add_argument('--shuffle_data', action='store_true',
                        help='Whether to shuffle data.')
    return parser.parse_args()


def main():
    args = parse_args()
    
    # Create directories if they don't exist
    os.makedirs(args.checkpoint_dir, exist_ok=True)
    os.makedirs(args.synth_data_dir, exist_ok=True)

    # Setup paths and names
    data_name = os.path.splitext(os.path.basename(args.data_path))[0]
    llm_name = args.llm_name
    llm_name_for_saving = llm_name.replace("/", "-")
    # "sample.csv", not <data>_GReaT<llm>_default_<idx>.csv: the run directory
    # already says which dataset and run this is. A non-default temperature gets
    # its own file, so regenerating at 0.8 cannot overwrite the 0.7 output.
    sample_name = ("sample.csv" if args.temperature == 0.7
                   else f"sample_T{args.temperature}.csv")
    output_path = os.path.join(args.synth_data_dir, sample_name)

    # Load and prepare data
    train, test = load_split(args.data_path, split_label=args.split_label,
                             num_sample=args.num_sample)

    # Default is the training-split size, which is what ReTabSyn always did.
    # Comparing against other generators needs one synthetic row per REAL row --
    # DAG and TabSyn both emit len(full dataset), e.g. 101,766 for diabetes_UCI
    # against a 91,589-row train split. --n_synth sets it explicitly.
    num_sample = args.n_synth if args.n_synth else len(train)
    print(f"Will generate {num_sample:,} synthetic rows "
          f"(train split is {len(train):,})")
    
    # SMOTE data augmentation
    N_aug = args.N_aug
    if N_aug == -114514:
        N_aug = suggest_synthetic_count(train)
        print(f"Suggesting {N_aug} synthetic samples for data augmentation using dynamic strategy")    
    elif N_aug < 0:
        ratio = abs(N_aug)
        N_aug = len(train) * ratio
        print(f"Suggesting {N_aug} synthetic samples for data augmentation which is {ratio} times of the training set")
        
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
    
    if args.shuffle_data:
        train = train.sample(
            frac=1,
            random_state=42 + args.test_idx,
        ).reset_index(drop=True)
        print("Shuffled training data")

    print("data dimension:", train.shape, test.shape)
    # Use first column as condition column, instead of target column
    # This aligns with the DPO training where target column correctness is used for reward
    cond_col = train.columns[0]
    print("columns in train:", train.columns)

    # Calculate max sequence length
    tokenizer = AutoTokenizer.from_pretrained(llm_name)
    max_seq_len = calculate_max_seq_len(train, tokenizer)
    print("max_seq_len:", max_seq_len)

    # FDGReaT rather than GReaT: it is a drop-in subclass that tallies every
    # discard reason during sampling, and whose parser can read a value
    # containing a comma. vendor/be_great is a gitignored symlink into
    # site-packages, so the fix has to live in tracked code to survive an
    # environment rebuild.
    great_kwargs = {
        "llm": args.llm_name,
        "efficient_finetuning": args.efficient_finetuning,
        "batch_size": args.batch_size,
        "epochs": args.duration,
        "fp16": True,
        "save_steps": args.save_steps,
        "experiment_dir": args.experiment_dir,
    }
    if args.efficient_finetuning == "lora":
        # Let be_great select the appropriate attention modules for the
        # selected model architecture (GPT-2 does not use q_proj/v_proj).
        great_kwargs["lora_config"] = {}

    model_great = FDGReaT(
        **great_kwargs
    )

    # Load checkpoint if exists and continuing training
    # Fixed names rather than great<llm>_checkpoint_<data>_<idx>: the run
    # directory already records the dataset and run, so repeating them in the
    # path only made it unreadable. "model" is the HuggingFace copy that
    # everything actually loads; "model_great" is GReaT's own format.
    checkpoint_path = os.path.join(args.checkpoint_dir, "model_great")
    base_model_path = os.path.join(args.checkpoint_dir, "model")
    
    # A saved model is ALWAYS loaded. This used to happen only under
    # --continue_training, while training was skipped whenever a model existed --
    # so a re-run with OVERWRITE=1 did neither, and generated from the freshly
    # constructed model above: stock GPT-2 that has never seen the table. It
    # produced a normal-looking sample.csv of garbage with no error.
    #
    # Now a saved model is either continued (--continue_training) or used as-is
    # to generate, and nothing is ever sampled from an untrained model. That also
    # makes regenerating at a new temperature a generation-only job.
    has_checkpoint = os.path.exists(checkpoint_path)
    if has_checkpoint:
        print(f"Loading checkpoint from {checkpoint_path}")
        model_great = FDGReaT.load_from_dir(checkpoint_path)

    # Train model
    trained = not has_checkpoint or args.continue_training
    if trained:
        print("Fitting!")
        model_great.fit(
            train,
            resume_from_checkpoint=args.resume_from_checkpoint,
            conditional_col=cond_col,
        )

    # Save whenever training ran, overwriting the checkpoint we continued from.
    # This used to be guarded on the checkpoint NOT existing, which is exactly
    # the case --continue_training cannot satisfy: it loads a checkpoint, trains
    # for however many epochs, and then skipped the save. Hours of training were
    # discarded with no error, and the sample below came from the continued
    # model while the on-disk checkpoint stayed at its pre-continuation state.
    if trained:
        os.makedirs(checkpoint_path, exist_ok=True)
        model_great.save(checkpoint_path)
        print(f"Saved checkpoint to {checkpoint_path}")

        base_model = model_great.model
        base_model.save_pretrained(base_model_path)
        print(f"Saved base model to {base_model_path}")

    # Same reason as in evaluate_fd.load_model: a value containing a comma
    # is otherwise parsed back truncated at the first one.
    model_great.multi_value_columns = comma_columns(train)
    if model_great.multi_value_columns:
        print(f"multi-value columns (contain ','): "
              f"{sorted(model_great.multi_value_columns)}")

    # Generate synthetic data
    print(f"Generating {num_sample:,} rows at temperature {args.temperature} -> {output_path}")
    synthetic_data = model_great.sample(n_samples=num_sample, max_length=max_seq_len,
                                        temperature=args.temperature,
                                        guided_sampling=args.guided_sampling)
    
    # Save synthetic data
    synthetic_data.to_csv(output_path, index=False)
    print(f"Saved synthetic data to {output_path}")

if __name__ == "__main__":
    main()
