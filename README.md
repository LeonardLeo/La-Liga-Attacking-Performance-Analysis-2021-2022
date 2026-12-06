# La Liga 2021–2022: Attacking and Team Performance Analysis

Scoring more goals is obviously important in football, but it does not tell the whole story of how a team attacks. Two sides can create chances of similar quality and finish the season with very different goal totals. Likewise, a team can concede fewer goals than its defensive numbers might suggest.

This project explores those differences using club-level statistics from the 2021–2022 La Liga season. Power BI provides an interactive view of team performance, while the Python analysis makes it possible to examine the underlying calculations and reproduce the results.

The focus is on comparing actual goals with expected goals, understanding the relationship between chance quality and league points, and looking at other aspects of performance such as possession and passing. It is a season-level analysis, rather than a match-by-match or player-level study.

![Actual and expected goals for the 19 clubs in the dataset](docs/attacking-overview.svg)

## Understanding the source

The [season dataset](data/laliga_2021_2022_powerbi_export_19_teams.csv) contains 19 team records with 56 columns. Each record describes a club's 38 league matches during the 2021–2022 season.

The table does not contain Athletic Bilbao, so it is not a complete league table. The original calculated positions place Valencia eighth and number the clubs after it one position higher than in the full league. The Python analysis treats these fields as source values rather than official finishing positions. It calculates separate comparison ranks within the 19 supplied clubs.

The upstream data provider and definitions of some advanced statistics are not documented. Comparisons are restricted to the 19 available clubs because expected goals estimates can differ between providers.

### The main fields

| Field | Meaning |
| --- | --- |
| MP, W, D, L | Matches played, wins, draws and losses |
| GF, GA, GD | Goals scored, goals conceded and goal difference |
| Pts | League points |
| xG | Recorded expected goals |
| xGA | Recorded expected goals against |
| xGD | Recorded expected goal difference |
| poss | Recorded possession percentage |
| pass completion | Recorded pass completion percentage |
| NPG | Field labelled non-penalty goals |
| YC, RC | Yellow and red cards |
| GP90, XG90, XA90 and rank fields | Additional rate and ranking values from the source |

Expected goals, commonly abbreviated to xG, assigns a value to a scoring opportunity based on how likely it is to result in a goal. Adding those estimates gives an idea of the quality and volume of the chances a team created. Expected goals against, or xGA, describes the chances that the opposing teams created.

Different providers may use different models to calculate those numbers. This project uses the expected goal estimates provided in the dataset rather than attempting to train a new model without shot-level data.

## Checking the data before comparing teams

The first Python script verifies the integrity of the source dataset using its SHA-256 fingerprint. It then checks for duplicate clubs, missing required fields and invalid numerical values.

The season totals must also reconcile. For example, wins, draws and losses should add up to the number of matches played. Points should equal three times the number of wins plus the number of draws, and goal difference should equal goals scored minus goals conceded.

All 19 supplied records pass these checks.

However, the missing team means the totals across the dataset do not balance as they would in a complete league. The supplied clubs have 255 wins and 258 losses, and their combined goals for and against are 908 and 915 respectively. These are counts across the 19-club subset, not whole-league totals.

The audit also found that 12 clubs have a recorded GP90 value that differs from goals scored divided by matches played beyond ordinary two-decimal rounding. The definition of that original field is not established. The project therefore calculates a new field called goals per match directly from GF and MP. It does not overwrite GP90 or guess what its original calculation was.

The recorded xGD can differ by 0.1 from xG minus xGA. The analysis uses the latter calculation consistently in its newly derived metrics. Fields such as shots per are preserved but not used in the core comparisons because their precise meaning is unclear.

## Comparing attacking performance

Real Madrid has the highest goals scored and expected goals totals among the supplied clubs, with 80 goals from a recorded xG of 74.4. Barcelona scored 68 from 62.1, while Atlético Madrid scored 65 from 52.8.

Looking at the difference between actual and expected goals makes for a more interesting comparison.

| Club | Goals | Expected goals | Goals minus xG |
| --- | ---: | ---: | ---: |
| Atlético Madrid | 65 | 52.8 | +12.2 |
| Sevilla | 53 | 43.5 | +9.5 |
| Valencia | 48 | 39.2 | +8.8 |
| Real Madrid | 80 | 74.4 | +5.6 |
| Real Sociedad | 40 | 53.8 | -13.8 |

Atlético Madrid recorded the largest positive difference, while Real Sociedad recorded the largest negative difference. Real Sociedad's expected goals total was higher than Atlético's, yet it scored 25 fewer goals.

That comparison would be lost if we looked only at the league table or total goals scored. The difference does not, by itself, establish whether finishing ability, tactics, goalkeeping, chance-model error or random variation explains the result. Shot-level records and a more detailed study would be needed to investigate those explanations.

## What happened at the other end of the pitch?

The defensive comparison uses goals conceded and the recorded expected goals against values.

Sevilla conceded 30 goals, the lowest total among the supplied teams. Real Madrid conceded 31 from a recorded expected goals against value of 47.1, a difference of minus 16.1. Levante conceded 76 from an expected figure of 56.1, a positive difference of 19.9.

The difference between goals conceded and xGA helps identify clubs whose results were substantially different from the chance estimates. It is not a standalone measure of defensive quality or goalkeeper ability. Several factors could contribute to it.

The visualisation places attacking and defensive differences on separate axes, making it possible to see which teams scored more than expected, conceded fewer than expected, or experienced a combination of the two.

## How do the performance measures relate to points?

To examine whether two measures tend to move together, the analysis calculates Pearson correlation. Its value ranges from minus one to plus one. A positive value indicates that higher values of one measure tend to accompany higher values of another. A negative value indicates the opposite direction.

| Measure | Correlation with points |
| --- | ---: |
| Recomputed expected goal difference | 0.8757 |
| Goals scored | 0.8604 |
| Pass completion | 0.8395 |
| Possession | 0.8332 |
| Expected goals | 0.7475 |
| Expected goals against | -0.6613 |
| Goals conceded | -0.8075 |

Among the comparisons shown, recomputed expected goal difference has the strongest positive linear relationship with points. Teams that created more expected goals than they allowed generally earned more points.

This is a descriptive result from 19 clubs in one season. It does not establish that increasing possession or pass completion will cause an improvement in results. The measures are related to one another, and league points and goals are already part of the same season's match outcomes. This is why the project does not present a correlation analysis as a predictive model.

## Exploring the Power BI report

The [Power BI report](LaLiga_2021-2022_Analysis.pbix) can be downloaded and opened in Power BI Desktop.

The Python analysis provides independently reproducible calculations and charts. Its automated tests cover the Python workflow rather than the Power BI report. Rankings in the report should be interpreted within the available 19-club dataset.

## Running the analysis

Python 3.11 was used for testing. Clone the repository and open a terminal in its root directory. Create and activate a virtual environment before installing the dependencies.

```bash
python -m venv .venv
```

On Windows PowerShell, use `.\.venv\Scripts\Activate.ps1`. On Linux or macOS, use `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python data_audit.py
python visualise.py
```

The last command loads the verified CSV, calculates the new team comparison metrics and produces the charts. There is no need to download another dataset.

| Generated file | Purpose |
| --- | --- |
| audit.json | Source validation and data coverage checks |
| team_comparison.csv | Season totals, new per-match measures and subset rankings |
| correlations.csv | Descriptive relationships between performance measures |
| summary.json | Key findings and interpretation limits |
| attacking_output.png | Comparison of actual and expected goals |
| expected_goals_residuals.png | Attacking and defensive differences |
| points_and_chance_quality.png | Expected goal difference, points and possession |

All five regression tests and the complete Python analysis passed in [this GitHub Actions run](https://github.com/LeonardLeo/LaLiga-2021-2022-Analysis/actions/runs/47646628052). The generated charts and tables are available in its artifact while GitHub retains it.

## Repository structure

```text
data/                        Season statistics for 19 clubs
data_audit.py                Source checks and data-quality report
analysis.py                  Derived metrics and descriptive comparisons
visualise.py                 Reproducible charts
test_analysis.py             Regression and full-data tests
docs/                        Verified overview and results
LaLiga_2021-2022_Analysis.pbix Power BI report
```

The structure keeps the data checks separate from the analysis, so it is possible to understand how each calculation was produced and which original fields were used.

## Where the project can go next

Extending the analysis to all 20 clubs would require comparable statistics for Athletic Bilbao from the same data provider. Match-level or shot-level data would also allow a more detailed study of how performance changes over time, home and away differences, and whether scoring above expected goals persists across seasons.

For the current project, the aim is to make the supplied season data understandable, preserve its limitations, and show how a simple set of football performance measures can provide a more informative comparison than goals or league position alone.
