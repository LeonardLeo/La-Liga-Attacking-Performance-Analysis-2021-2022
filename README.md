# La Liga Attacking Performance Analysis 2021-2022

I wanted to compare how many goals La Liga teams scored with the quality of the chances they created. Real Sociedad, for instance, recorded more expected goals than Atlético Madrid but finished the season with 25 fewer goals.

I built the original report in Power BI and used Python to examine the season totals, compare actual goals with expected goals, and look at how those figures relate to league points.

![Actual goals, expected goals and finishing differences](docs/chance-quality.svg)

## Attacking performance

Real Madrid leads the available teams with 80 goals from an expected total of 74.4. Atlético Madrid had the largest positive difference between goals and xG, while Real Sociedad had the largest negative difference.

| Club | Goals | xG | Goals minus xG |
| --- | ---: | ---: | ---: |
| Atlético Madrid | 65 | 52.8 | +12.2 |
| Sevilla | 53 | 43.5 | +9.5 |
| Valencia | 48 | 39.2 | +8.8 |
| Real Madrid | 80 | 74.4 | +5.6 |
| Real Sociedad | 40 | 53.8 | -13.8 |

The chart compares both figures for every available club and shows the difference on a separate scale. It uses the expected goals estimates in the source data. A team scoring above xG in one season does not, by itself, establish that it has better finishers.

## Defensive performance and league points

Sevilla conceded 30 goals, the fewest among the supplied clubs. Real Madrid conceded 31 from an xGA of 47.1, while Levante conceded 76 from an xGA of 56.1.

I also calculated the Pearson correlation between points and several season statistics.

| Measure | Correlation with points |
| --- | ---: |
| Expected goal difference (xG minus xGA) | 0.8757 |
| Goals scored | 0.8604 |
| Pass completion | 0.8395 |
| Possession | 0.8332 |
| Expected goals | 0.7475 |
| Expected goals against | -0.6613 |
| Goals conceded | -0.8075 |

Expected goal difference had the strongest positive correlation with points among the measures compared. These are associations across 19 clubs in one season, not estimates of how a change in possession or chance quality would affect points.

## Data

The [CSV](data/laliga_2021_2022_powerbi_export_19_teams.csv) contains season totals for 19 clubs, each with 38 matches. Athletic Bilbao is missing, so the rankings in the Python analysis refer only to the available clubs.

I checked the file fingerprint and reconciled wins, draws, losses, points and goal difference. All 19 records pass those checks. Some of the original rate fields are not documented, and 12 clubs have a GP90 value that differs from goals divided by matches. I calculate goals per match directly from GF and MP instead. Expected goal difference is calculated from xG minus xGA.

The source does not identify the xG provider. There are no shot-level or match-level records in the dataset, so I have not attempted to estimate finishing ability or predict future performance.

## Power BI and Python

Open the [Power BI report](LaLiga_2021-2022_Analysis.pbix) in Power BI Desktop. It has a league overview and a team analysis page, where individual clubs can be compared using their season statistics.

![Original Power BI league overview with team points and attacking indicators](Images/Screenshot%202025-01-27%20181414.png)

[View the original team analysis page for Rayo Vallecano](Images/Screenshot%202025-01-27%20181232.png). The screenshots show the original dashboard; the Python figures use the recalculated measures described in the Data section.

The Python scripts produce the season comparison shown above, the attacking and defensive residuals, and a comparison of expected goal difference and points.

Using Python 3.11, run:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python data_audit.py
python visualise.py
```

The output is saved in `results/`.

| File | Contents |
| --- | --- |
| `audit.json`, `summary.json` | Data checks and findings |
| `team_comparison.csv` | Season totals, per-match measures and subset rankings |
| `correlations.csv` | Correlation matrix |
| `portfolio_overview.png` | Paired goals and xG comparison with signed differences |
| `attacking_output.png` | Actual and expected goals |
| `expected_goals_residuals.png` | Attacking and defensive differences |
| `points_and_chance_quality.png` | Expected goal difference, points and possession |

The [five analysis tests](https://github.com/LeonardLeo/La-Liga-Attacking-Performance-Analysis-2021-2022/actions/runs/47646956281) check the source data and the Python calculations. They do not test the Power BI report.
