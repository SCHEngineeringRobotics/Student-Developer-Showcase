#Linear SingleVariable regression for Jonathan Taylor between 2020-2025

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
#sorts data using pandas, grouping by season
SeasonSummary = (
    jt_snaps.groupby("season", as_index=False)
    .agg(
        games_played=("week", "count"),
        avg_offense_percentage=("week", "mean"),
        total_offensive_snaps=("week", "sum")
    )
    .sort_values("season")
)


