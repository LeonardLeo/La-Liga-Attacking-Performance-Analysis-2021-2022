"""Audit the recovered 2021-2022 team table without fabricating the missing club."""
import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

SOURCE = Path("data/laliga_2021_2022_powerbi_export_19_teams.csv")
SOURCE_SHA256 = "67e7f435967df83b0fb84c5cc3811ee1736eca80037151ab222b7d3d2fb051d1"
NUMERIC = ["MP","W","D","L","GF","GA","GD","Pts","Pts/MP","xG","xGA","xGD",
           "xGD/90","GP90","XG90","XA90","poss","pass completion","NPG","shots per"]
EXPECTED_CLUBS = {"Real Madrid","Barcelona","Atlético Madrid","Sevilla","Betis",
    "Real Sociedad","Villarreal","Athletic Bilbao","Valencia","Osasuna","Celta Vigo",
    "Rayo Vallecano","Elche","Espanyol","Getafe","Mallorca","Cádiz","Granada","Levante","Alavés"}


def load_data(path=SOURCE, verify=True):
    path = Path(path)
    if verify and hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Original CSV integrity check failed")
    df = pd.read_csv(path, keep_default_na=False)
    if not {"Squad", *NUMERIC}.issubset(df.columns):
        raise ValueError("Missing required season fields")
    if df.empty or df.Squad.duplicated().any():
        raise ValueError("Empty table or duplicate club")
    df[NUMERIC] = df[NUMERIC].apply(pd.to_numeric, errors="raise")
    if not df[NUMERIC].abs().lt(float("inf")).all().all():
        raise ValueError("Non-finite season statistics")
    if not df.MP.gt(0).all() or not df[["W","D","L","GF","GA","Pts","xG","xGA"]].ge(0).all().all():
        raise ValueError("Invalid match totals")
    if not df.MP.eq(df.W + df.D + df.L).all():
        raise ValueError("Match record does not reconcile")
    if not df.Pts.eq(3*df.W+df.D).all() or not df.GD.eq(df.GF-df.GA).all():
        raise ValueError("Points or goal difference do not reconcile")
    if verify and (len(df) != 19 or len(df.columns) != 56):
        raise ValueError("Unexpected recovered table dimensions")
    return df


def audit(df):
    return {
        "rows": len(df), "columns": len(df.columns),
        "expected_clubs": len(EXPECTED_CLUBS),
        "missing_clubs": sorted(EXPECTED_CLUBS-set(df.Squad)),
        "unexpected_clubs": sorted(set(df.Squad)-EXPECTED_CLUBS),
        "matches_per_club": sorted(int(v) for v in df.MP.unique()),
        "wins": int(df.W.sum()), "losses": int(df.L.sum()),
        "goals_for": int(df.GF.sum()), "goals_against": int(df.GA.sum()),
        "gp90_disagreement_clubs": df.loc[(df.GP90-df.GF/df.MP).abs()>.0051,"Squad"].tolist(),
        "max_xgd_rounding_difference": round(float((df.xGD-(df.xG-df.xGA)).abs().max()),3),
        "interpretation": "Partial season table. Exported ranks are not verified league positions. GP90 and shots per have uncertain definitions."
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=Path("results/audit.json"))
    args = parser.parse_args()
    result = audit(load_data(args.input))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
