"""Association-rule calibration experiment (see docs/ar/).

This package is dataset-agnostic: every dataset-specific value comes from a
dataset card, ``configs/ar/datasets/<name>.yaml`` (protocol S09, §13 G1).
No module here may contain a dataset name, column name, value or count.
"""

__all__ = ["cards", "runs", "prepare_data"]
