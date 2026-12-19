from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from stats import queries
from stats.filters import Filters


class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_data", verbosity=0)

    def test_totals_match_the_official_records(self):
        season = queries.leaders(Filters(season=2016))
        self.assertEqual((season["batting"][0]["player"], season["batting"][0]["runs"]), ("V Kohli", 973))
        self.assertEqual((season["bowling"][0]["player"], season["bowling"][0]["wickets"]), ("B Kumar", 23))
        self.assertEqual(queries.finals()[2016].winner, "Sunrisers Hyderabad")

    def test_head_to_head_adds_up(self):
        summary = queries.summary(Filters(team="Mumbai Indians"))
        rows = queries.records(Filters(team="Mumbai Indians"))
        self.assertEqual(sum(r["won"] for r in rows), summary["won"])
        self.assertEqual(sum(r["won"] + r["lost"] for r in rows), summary["decided"])

    def test_pages(self):
        home = reverse("dashboard")
        self.assertContains(self.client.get(home, {"team": "Chennai Super Kings"}), "Champions in 2010, 2011")
        self.assertContains(self.client.get(home, {"team": "Gujarat Titans", "season": "2008"}), "didn’t play in 2008")
        self.assertRedirects(self.client.get(home, {"season": "1999"}), "/?")
        self.assertRedirects(self.client.get(reverse("players"), {"q": "bumrah"}), reverse("player", args=["JJ Bumrah"]))
        self.assertEqual(self.client.get(reverse("player", args=["Nobody"])).status_code, 404)

    def test_export_follows_the_filters(self):
        rows = self.client.get(reverse("export", args=["batting"]), {"season": "2016"}).content.decode().splitlines()
        self.assertTrue(rows[1].startswith("V Kohli,113,973"))


    def test_season_remains_visible_before_its_final(self):
        queries.finals()[2016].delete()
        self.assertNotIn(2016, queries.finals())
        response = self.client.get(reverse("dashboard"), {"season": "2016"})
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.context["final"])
