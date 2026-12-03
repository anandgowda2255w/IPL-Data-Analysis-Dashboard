"""The season and team chosen on the page."""
from dataclasses import dataclass
from urllib.parse import urlencode

from django.db.models import Q

from .teams import COLOURS


@dataclass(frozen=True)
class Filters:
    season: int | None = None
    team: str | None = None

    @classmethod
    def from_query(cls, query) -> "Filters":
        season, team = query.get("season", ""), query.get("team", "")
        return cls(int(season) if season.isascii() and season.isdigit() and len(season) == 4 else None,
                   team if team in COLOURS else None)

    def url(self, **changes) -> str:
        values = {"season": self.season, "team": self.team, **changes}
        return "?" + urlencode({k: v for k, v in values.items() if v})

    @property
    def matches(self) -> Q:
        q = Q(season=self.season) if self.season else Q()
        return q & (Q(team1=self.team) | Q(team2=self.team)) if self.team else q

    @property
    def players(self) -> Q:
        """The same choice, for tables with one row per team and match."""
        q = Q(match__season=self.season) if self.season else Q()
        return q & Q(team=self.team) if self.team else q
