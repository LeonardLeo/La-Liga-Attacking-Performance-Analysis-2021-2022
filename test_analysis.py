from statistics import correlation

import pytest

from data_audit import SOURCE, load_data, audit
from analysis import derive_metrics, analyse
from visualise import charts


def test_original_data():
    df=load_data()
    result=audit(df)
    assert result["rows"]==19
    assert result["columns"]==56
    assert result["missing_clubs"]==["Athletic Bilbao"]
    assert result["matches_per_club"]==[38]


def test_integrity_rejects_modified_csv(tmp_path):
    path=tmp_path/"modified.csv"
    path.write_bytes(SOURCE.read_bytes()+b"\n")
    with pytest.raises(ValueError,match="integrity"):
        load_data(path)


def test_inconsistent_points_rejected(tmp_path):
    df=load_data()
    df.loc[df.index[0],"Pts"]+=1
    path=tmp_path/"bad.csv"
    df.to_csv(path,index=False)
    with pytest.raises(ValueError,match="Points"):
        load_data(path,verify=False)


def test_derived_metrics_are_not_exported_ranks():
    df=load_data()
    result=derive_metrics(df)
    madrid=result.loc[result.Squad=="Real Madrid"].iloc[0]
    assert madrid.goals_per_match==pytest.approx(80/38)
    assert madrid.goals_minus_xg==pytest.approx(5.6)
    assert madrid.subset_goals_rank==1
    assert "Athletic Bilbao" not in result.Squad.values
    assert "goals_per_match" not in df.columns


def test_full_pipeline(tmp_path):
    df=load_data()
    teams,summary=analyse(df,tmp_path)
    charts(teams,tmp_path)
    assert summary["leaders"]["goals"]["club"]=="Real Madrid"
    assert summary["leaders"]["lowest_goals_minus_xg"]["club"]=="Real Sociedad"
    expected = correlation(df.Pts.tolist(), (df.xG-df.xGA).tolist())
    assert summary["points_correlations"]["expected_goal_difference"]==pytest.approx(expected,abs=.00005)
    for name in ["summary.json","team_comparison.csv","correlations.csv","attacking_output.png","expected_goals_residuals.png","points_and_chance_quality.png"]:
        assert (tmp_path/name).stat().st_size>0
