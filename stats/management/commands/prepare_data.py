"""Turn ball-by-ball rows into one row per player and match: the small files in data/."""
from pathlib import Path

import pandas as pd
from django.conf import settings
from django.core.management.base import BaseCommand

BOWLER_EXTRAS = ["wides", "noballs"]  # byes and leg byes don't count against the bowler


def batting(balls: pd.DataFrame) -> pd.DataFrame:
    keys = ["match_id", "batting_team"]
    runs = balls.assign(faced=1 - balls.is_wide, fours=balls.runs_batter.eq(4), sixes=balls.runs_batter.eq(6)) \
        .groupby([*keys, "batter"])[["runs_batter", "faced", "fours", "sixes"]].sum()
    out = balls[balls.player_out.notna() & balls.wicket_kind.ne("retired hurt")].groupby([*keys, "player_out"]).size()
    # A batter can be run out without facing a ball, so keep players found in either table
    table = runs.join(out.rename("outs").rename_axis([*keys, "batter"]), how="outer").fillna(0).astype(int)
    return table.reset_index().set_axis(["match_id", "team", "player", "runs", "balls", "fours", "sixes", "outs"], axis=1)


def bowling(balls: pd.DataFrame) -> pd.DataFrame:
    extras = balls.extras_runs.where(balls.extras_type.isin(BOWLER_EXTRAS), 0)
    table = balls.assign(legal=1 - balls[["is_wide", "is_noball"]].max(axis=1), conceded=balls.runs_batter + extras) \
        .groupby(["match_id", "bowling_team", "bowler"])[["legal", "conceded", "bowler_wicket"]].sum().reset_index()
    return table.set_axis(["match_id", "team", "player", "balls", "runs", "wickets"], axis=1)


def innings(balls: pd.DataFrame) -> pd.DataFrame:
    table = balls.groupby(["match_id", "innings", "batting_team"]).total_runs.sum().reset_index()
    return table.set_axis(["match_id", "number", "team", "runs"], axis=1)


class Command(BaseCommand):
    help = "Build the files in data/ from a matches.csv and a ball-by-ball deliveries.csv."

    def add_arguments(self, parser):
        parser.add_argument("matches", type=Path)
        parser.add_argument("deliveries", type=Path)

    def handle(self, *args, matches, deliveries, **options):
        balls = pd.read_csv(deliveries, low_memory=False)
        balls = balls[balls.innings <= 2]  # leave out super overs
        columns = ["match_id", "date", "season", "venue", "team1", "team2", "winner", "win_by_runs", "win_by_wickets",
                   "player_of_match"]
        files = {"matches": pd.read_csv(matches)[columns].astype({"win_by_runs": "Int64", "win_by_wickets": "Int64"}),
                 "innings": innings(balls), "batting": batting(balls), "bowling": bowling(balls)}
        for name, table in files.items():
            table.to_csv(settings.DATA_DIR / f"{name}.csv", index=False, lineterminator="\n")
            self.stdout.write(f"{name}: {len(table)} rows")
