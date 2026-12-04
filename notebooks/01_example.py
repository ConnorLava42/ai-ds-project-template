# ---
# jupyter:
#   jupytext:
#     formats: ipynb,py:percent
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # 01 - Example notebook
# Edit this `.py` file (or the paired `.ipynb` in Jupyter/VS Code - jupytext keeps them in sync).
# Reusable logic belongs in `src/project_name/`; keep notebooks for narrative and plots.

# %%
from datetime import date

import pandas as pd

from project_name.config import FIGURES_DIR, RAW_DATA_DIR
from project_name.timeutils import periods_in_day

# %%
days = pd.date_range("2024-03-29", "2024-04-02", freq="D").date
pd.DataFrame({"day": days, "settlement_periods": [periods_in_day(d) for d in days]})

# %%
print(RAW_DATA_DIR, FIGURES_DIR, periods_in_day(date(2024, 10, 27)))
