#Linear SingleVariable regression for Jonathan Taylor between 2020-2026

import nflreadpy as nfl
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

#loads snap count dataset between 2020 & 2025
snaps = nfl.load_snap_counts(list(range(2020,2026))).to_pandas()

#grabs data exclusively from the stats of Jonathan Taylor from snaps
jt_snaps = snaps[
    (snaps["pfr_player_id"] == "TaylJo02")
    & (snaps["game_type"] == "REG")
    & (snaps["season"].between(2020, 2026))
]

