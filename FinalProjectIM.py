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
#sorts data using pandas, grouping by season and loading to numpy
SeasonSummary = (
    jt_snaps.groupby("season", as_index=False)
    .agg(
        games_played=("week", "count"),
        avg_offense_pct=("offense_pct", "mean"),
        total_offensive_snaps=("offense_snaps", "sum")
    )
    .sort_values("season")
)

print("Jonathan Taylor snap counts from 2020-2025:")
print(SeasonSummary.to_string(index=False))

X = SeasonSummary["season"].to_numpy().reshape(-1, 1)
y_percentage = SeasonSummary["avg_offense_pct"].to_numpy()
y_snaps = SeasonSummary["total_offensive_snaps"].to_numpy()

#build single-variable regressions for data and predict 2026 results
pct_model = LinearRegression()
pct_model.fit(X, y_percentage)
snaps_model = LinearRegression()
snaps_model.fit(X, y_snaps)

pred_2026_pct = pct_model.predict(np.array([[2026]]))[0]
pred_2026_snaps = snaps_model.predict(np.array([[2026]]))[0]

#prints numpy table with past season values, prints linear slope prediction for 2026
print("\nresults")
print(f"Snap % slope: {pct_model.coef_[0]:+.4f} per year / 2026 prediction: {pred_2026_pct:.2%}")
print(f"Snaps Slope: {snaps_model.coef_[0]:+.1f} snaps/year / 2026 prediction: {pred_2026_snaps:.0f} snaps")
