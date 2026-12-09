import nflreadpy as nfl
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

Seasons = list(range(2020,2026))
Weekly = nfl.load_player_stats(Seasons, summary_level="week").to_pandas()
Snaps = nfl.load_snap_counts(Seasons).to_pandas()
PBP = nfl.load_pbp(Seasons).to_pandas()