"""Compare attacking output and defensive performance across the 19 supplied clubs."""
import argparse
import json
from pathlib import Path

from data_audit import SOURCE, load_data, audit


def derive_metrics(df):
    result = df.copy()
    result["goals_per_match"] = result.GF / result.MP
    result["goals_against_per_match"] = result.GA / result.MP
    result["expected_goals_per_match"] = result.xG / result.MP
    result["expected_goals_against_per_match"] = result.xGA / result.MP
    result["goals_minus_xg"] = result.GF - result.xG
    result["goals_against_minus_xga"] = result.GA - result.xGA
    result["expected_goal_difference"] = result.xG - result.xGA
    result["points_per_match"] = result.Pts / result.MP
    # Ranks are explicitly within the recovered subset, never official league positions.
    for name, field, ascending in [
        ("subset_goals_rank","GF",False), ("subset_xg_rank","xG",False),
        ("subset_defence_rank","GA",True), ("subset_xga_rank","xGA",True),
        ("subset_points_rank","Pts",False)]:
        result[name] = result[field].rank(method="min",ascending=ascending).astype(int)
    return result


def analyse(df, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    teams = derive_metrics(df)
    fields = ["Squad","MP","Pts","GF","GA","GD","xG","xGA","poss","pass completion",
              "goals_per_match","goals_against_per_match","expected_goals_per_match",
              "expected_goals_against_per_match","goals_minus_xg","goals_against_minus_xga",
              "expected_goal_difference","points_per_match","subset_goals_rank",
              "subset_xg_rank","subset_defence_rank","subset_xga_rank","subset_points_rank"]
    teams[fields].round(4).to_csv(output/"team_comparison.csv",index=False)
    metrics = ["xG","xGA","expected_goal_difference","poss","pass completion","GF","GA"]
    # Descriptive associations in a small, single-season subset, not a prediction model.
    correlations = teams[["Pts",*metrics]].corr()
    correlations.round(4).to_csv(output/"correlations.csv")
    def leader(field, highest=True):
        row = teams.loc[teams[field].idxmax() if highest else teams[field].idxmin()]
        return {"club": row.Squad, "value": round(float(row[field]),3)}
    summary = {"audit":audit(df),
               "leaders":{"goals":leader("GF"),"expected_goals":leader("xG"),
                          "best_goals_minus_xg":leader("goals_minus_xg"),
                          "lowest_goals_minus_xg":leader("goals_minus_xg",False),
                          "fewest_goals_against":leader("GA",False),
                          "lowest_goals_against_minus_xga":leader("goals_against_minus_xga",False)},
               "points_correlations":correlations.Pts.drop("Pts").round(4).to_dict(),
               "interpretation":"19-club subset of 2021-2022. No missing club imputation, no league-wide totals, no causal or future-performance claim."}
    (output/"summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))
    return teams,summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=SOURCE)
    parser.add_argument("--output",type=Path,default=Path("results"))
    args = parser.parse_args()
    analyse(load_data(args.input),args.output)


if __name__ == "__main__":
    main()
