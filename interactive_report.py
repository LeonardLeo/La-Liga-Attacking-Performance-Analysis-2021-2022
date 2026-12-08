from pathlib import Path
from data_audit import load_data
from analysis import derive_metrics
def build(output=Path("results/explorer.html")):
    df=derive_metrics(load_data())
    cols=["Squad","MP","Pts","GF","GA","xG","xGA","poss","pass completion","goals_minus_xg","goals_against_minus_xga","expected_goal_difference","points_per_match"]
    data=df[cols].to_json(orient="records",force_ascii=True)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(Path("explorer.html").read_text(encoding="utf-8").replace("__DATA__",data.replace("<","\\u003c"),1),encoding="utf-8")
    return output
if __name__=="__main__":print(build())
