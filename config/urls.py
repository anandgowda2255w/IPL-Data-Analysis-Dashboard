from django.urls import path, re_path

from stats import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("players/", views.players, name="players"),
    path("players/<str:name>/", views.player, name="player"),
    re_path(r"^export/(?P<table>matches|batting|bowling)\.csv$", views.export, name="export"),
]
