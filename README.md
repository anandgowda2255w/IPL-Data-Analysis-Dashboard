# IPL Data Analysis Dashboard

IPLデータ分析ダッシュボード

A dashboard of every Indian Premier League season from 2008 to 2026. Pick a team and the page takes on its colours.

![Team page for Chennai Super Kings](docs/team.png)

- Filter by team and season.
- See the top run scorers and wicket takers, head-to-head records and how scores have changed over the years.
- Look up any player's career, season by season.
- Download the filtered data as CSV for Excel or Power BI.

## Run it

You need Python 3.12 or newer. The data is included.

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py load_data
python manage.py runserver
```

Then open http://localhost:8000.

It uses SQLite unless `MYSQL_DATABASE` is set. For MySQL, run `pip install mysqlclient` and set `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD` and `MYSQL_HOST`.

## Open it in Power BI

With the site running, choose **Get data > Web** and enter one of these addresses. Add `?season=2016` or `?team=Mumbai+Indians` to filter.

- `http://localhost:8000/export/matches.csv`
- `http://localhost:8000/export/batting.csv`
- `http://localhost:8000/export/bowling.csv`

## Where things are

| File or folder | Contents |
| --- | --- |
| `data/` | Match, innings, batting and bowling tables |
| `stats/management/commands/` | `prepare_data` builds those tables from ball-by-ball data with Pandas, and `load_data` puts them in the database |
| `stats/queries.py` | Every statistic on the site |
| `stats/charts.py` | Layout of the season chart |
| `stats/teams.py` | Team colours |
| `stats/templates/`, `stats/static/` | Pages and styles |

Run the tests with `python manage.py test`.

## Data

The match data comes from [Cricsheet](https://cricsheet.org), through [ipl-data-analysis](https://github.com/AryanRanebit/ipl-data-analysis), and is available under the [ODC Attribution License](data/LICENSE.txt). It was summed into one row per player and match. Super overs are not counted, and matches decided by one have no winner here.

The Barlow Condensed font is under the [SIL Open Font License](stats/static/stats/fonts/LICENSE).

Season titles use confirmed final match IDs from Cricsheet in `stats/final_matches.py`. Add the official match ID when a new final is played. In-progress seasons remain available for analysis.
