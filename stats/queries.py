"""Every number on the site comes from here."""
from collections import Counter

from django.db.models import Avg, Count, F, Max, Q, Sum

from .final_matches import FINAL_MATCH_IDS
from .filters import Filters
from .models import Batting, Bowling, Innings, Match


def ratio(a, b, times=1) -> float | None:
    return round(a * times / b, 1 if times > 1 else 2) if b else None


def finals() -> dict[int, Match]:
    """Completed finals present in the imported data."""
    return {m.season: m for m in Match.objects.filter(pk__in=FINAL_MATCH_IDS.values()).exclude(winner="")}


def batters(q: Q):
    return Batting.objects.filter(q).values("player").annotate(
        best=Max("runs"), runs=Sum("runs"), balls=Sum("balls"), outs=Sum("outs"), fours=Sum("fours"), sixes=Sum("sixes"),
        matches=Count("match", distinct=True)).order_by("-runs", "player")


def bowlers(q: Q):
    return Bowling.objects.filter(q).values("player").annotate(
        best=Max("wickets"), wickets=Sum("wickets"), balls=Sum("balls"), runs=Sum("runs"),
        matches=Count("match", distinct=True)).order_by("-wickets", "runs", "player")


def with_rates(row: dict, kind: str) -> dict:
    if kind == "batting":
        return {**row, "average": ratio(row["runs"], row["outs"]), "strike_rate": ratio(row["runs"], row["balls"], 100)}
    return {**row, "average": ratio(row["runs"], row["wickets"]), "economy": ratio(row["runs"] * 6, row["balls"])}


def leaders(filters: Filters, count: int = 10) -> dict[str, list[dict]]:
    return {"batting": [with_rates(r, "batting") for r in batters(filters.players)[:count]],
            "bowling": [with_rates(r, "bowling") for r in bowlers(filters.players)[:count]]}


def summary(filters: Filters) -> dict:
    matches = Match.objects.filter(filters.matches)
    totals = matches.aggregate(played=Count("id"), chased=Count("id", filter=Q(win_by_wickets__isnull=False)),
                               decided=Count("id", filter=~Q(winner="")), won=Count("id", filter=Q(winner=filters.team)))
    return {**totals,
            "highest": Innings.objects.filter(filters.players).select_related("match").order_by("-runs").first(),
            "sixes": Batting.objects.filter(filters.players).aggregate(n=Sum("sixes"))["n"] or 0,
            "win_rate": ratio(totals["won"], totals["decided"], 100),
            "chase_rate": ratio(totals["chased"], totals["decided"], 100)}


def records(filters: Filters) -> list[dict]:
    """Wins and losses of every team, or of the chosen team against each opponent."""
    won, lost = Counter(), Counter()
    for m in Match.objects.filter(filters.matches).exclude(winner=""):
        loser = m.team2 if m.winner == m.team1 else m.team1
        if filters.team:
            (won if m.winner == filters.team else lost)[loser if m.winner == filters.team else m.winner] += 1
        else:
            won[m.winner] += 1
            lost[loser] += 1
    rows = [{"team": t, "won": won[t], "lost": lost[t], "rate": round(100 * won[t] / (won[t] + lost[t]))}
            for t in won | lost]
    return sorted(rows, key=lambda r: (-r["rate"], -r["won"], r["team"]))


def first_innings(team: str | None) -> dict[int, float]:
    """Average total of the side batting first, by season."""
    rows = Innings.objects.filter(Filters(team=team).players, number=1)
    return dict(rows.values_list("match__season").annotate(average=Avg("runs")).order_by("match__season"))


def player_seasons(player: str) -> list[dict]:
    """One row per season, with batting and bowling side by side."""
    seasons = {}
    for kind, model in (("batting", Batting), ("bowling", Bowling)):
        fields = ("runs", "balls", "outs", "sixes") if kind == "batting" else ("wickets", "runs", "balls")
        rows = model.objects.filter(player=player).values(season=F("match__season")).annotate(
            **{f"sum_{f}": Sum(f) for f in fields})
        for row in rows:
            clean = {k.removeprefix("sum_"): v for k, v in row.items()}
            seasons.setdefault(row["season"], {"season": row["season"]})[kind] = with_rates(clean, kind)
    return [seasons[s] for s in sorted(seasons)]


def player_names() -> list[str]:
    return sorted(set(Batting.objects.values_list("player", flat=True)) | set(Bowling.objects.values_list("player", flat=True)))
