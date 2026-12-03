from django.db import models


class Match(models.Model):
    id = models.PositiveIntegerField(primary_key=True)
    date = models.DateField()
    season = models.PositiveSmallIntegerField(db_index=True)
    venue = models.CharField(max_length=150)
    team1 = models.CharField(max_length=60)
    team2 = models.CharField(max_length=60)
    winner = models.CharField(max_length=60, blank=True)  # blank for ties and abandoned matches
    win_by_runs = models.PositiveSmallIntegerField(null=True)
    win_by_wickets = models.PositiveSmallIntegerField(null=True)
    player_of_match = models.CharField(max_length=60, blank=True)


class Innings(models.Model):
    match = models.ForeignKey(Match, models.CASCADE)
    number = models.PositiveSmallIntegerField()
    team = models.CharField(max_length=60)
    runs = models.PositiveSmallIntegerField()


class Batting(models.Model):
    match = models.ForeignKey(Match, models.CASCADE)
    team = models.CharField(max_length=60)
    player = models.CharField(max_length=60, db_index=True)
    runs = models.PositiveSmallIntegerField()
    balls = models.PositiveSmallIntegerField()
    fours = models.PositiveSmallIntegerField()
    sixes = models.PositiveSmallIntegerField()
    outs = models.PositiveSmallIntegerField()


class Bowling(models.Model):
    match = models.ForeignKey(Match, models.CASCADE)
    team = models.CharField(max_length=60)
    player = models.CharField(max_length=60, db_index=True)
    balls = models.PositiveSmallIntegerField()
    runs = models.PositiveSmallIntegerField()
    wickets = models.PositiveSmallIntegerField()
