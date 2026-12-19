import csv

from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render

from . import queries
from .charts import season_chart
from .filters import Filters
from .models import Match
from .teams import COLOURS, DEFAULT


def page(request, template: str, filters: Filters, context: dict):
    band, ink = COLOURS.get(filters.team, DEFAULT)
    return render(request, f"stats/{template}.html", {"band": band, "ink": ink, "filters": filters, **context})


def dashboard(request):
    filters = Filters.from_query(request.GET)
    finals = queries.finals()
    seasons = list(Match.objects.order_by('season').values_list('season', flat=True).distinct())
    if filters.season and filters.season not in seasons:
        return redirect(f"{request.path}{filters.url(season=None)}")
    trend = season_chart(seasons, queries.first_innings(filters.team))
    for point in trend.get("points", []):
        point["url"] = filters.url(season=None if point["season"] == filters.season else point["season"])
    return page(request, "dashboard", filters, {
        "seasons": seasons[::-1], "teams": sorted(COLOURS), "trend": trend,
        "every_season": filters.url(season=None), "final": finals.get(filters.season),
        "titles": [s for s, m in sorted(finals.items()) if m.winner == filters.team],
        "summary": queries.summary(filters), "leaders": queries.leaders(filters), "records": queries.records(filters),
    })


def players(request):
    """Search by name, going straight to the player when only one fits."""
    text = request.GET.get("q", "").strip()
    names = queries.player_names()
    found = [n for n in names if text.lower() in n.lower()]
    if text in names or len(found) == 1:
        return redirect("player", name=text if text in names else found[0])
    return page(request, "players", Filters(), {"text": text, "found": found})


def player(request, name: str):
    seasons = queries.player_seasons(name)
    if not seasons:
        raise Http404
    q = queries.Q(player=name)
    batting, bowling = queries.batters(q).first(), queries.bowlers(q).first()
    return page(request, "player", Filters(), {
        "name": name, "seasons": seasons[::-1],
        "batting": batting and queries.with_rates(batting, "batting"),
        "bowling": bowling and queries.with_rates(bowling, "bowling"),
        "most_runs": max((s["batting"]["runs"] for s in seasons if "batting" in s), default=0) or 1,
        "most_wickets": max((s["bowling"]["wickets"] for s in seasons if "bowling" in s), default=0) or 1,
    })


def export(request, table: str):
    """The filtered data as CSV, for Excel or Power BI."""
    filters = Filters.from_query(request.GET)
    if table == "matches":
        rows = list(Match.objects.filter(filters.matches).order_by("date").values())
    else:
        source = {"batting": queries.batters, "bowling": queries.bowlers}[table]
        rows = [queries.with_rates(r, table) for r in source(filters.players)]
    response = HttpResponse("﻿", content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="ipl-{table}.csv"'
    if rows:
        writer = csv.DictWriter(response, rows[0])
        writer.writeheader()
        writer.writerows(rows)
    return response
