import csv

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from stats.models import Batting, Bowling, Innings, Match

TABLES = {"matches": Match, "innings": Innings, "batting": Batting, "bowling": Bowling}


def read(name: str, model):
    with open(settings.DATA_DIR / f"{name}.csv", encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if model is Match:
                row["id"] = row.pop("match_id")
                row["win_by_runs"] = row["win_by_runs"] or None
                row["win_by_wickets"] = row["win_by_wickets"] or None
            yield model(**row)


class Command(BaseCommand):
    help = "Replace the database contents with the files in data/."

    @transaction.atomic
    def handle(self, *args, **options):
        Match.objects.all().delete()
        for name, model in TABLES.items():
            model.objects.bulk_create(read(name, model), batch_size=1000)
        self.stdout.write(f"Loaded {Match.objects.count()} matches.")
