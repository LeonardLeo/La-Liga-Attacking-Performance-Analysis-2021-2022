"""Visualise team season totals and expected goals without implying full league coverage."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from data_audit import SOURCE, load_data
from analysis import analyse


def charts(teams, output):
    output=Path(output)
    with plt.rc_context({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,
                         "figure.facecolor":"#f6f4ef","axes.facecolor":"#f6f4ef"}):
        ordered=teams.sort_values("GF")
        y=np.arange(len(ordered))
        fig,ax=plt.subplots(figsize=(10,8))
        ax.barh(y-.18,ordered.GF,height=.34,color="#336d68",label="Goals scored")
        ax.barh(y+.18,ordered.xG,height=.34,color="#c39d73",label="Expected goals")
        ax.set_yticks(y,ordered.Squad)
        ax.set(title="Attacking output versus expected goals",xlabel="Season total")
        ax.legend(frameon=False,loc="lower right")
        fig.text(.12,.015,"2021-2022 recovered export: 19 clubs. Athletic Bilbao is missing.",fontsize=10)
        fig.tight_layout(rect=[0,.04,1,1])
        fig.savefig(output/"attacking_output.png",dpi=160)
        plt.close(fig)

        fig,ax=plt.subplots(figsize=(10,7))
        ax.axhline(0,color="#999999",linewidth=.8)
        ax.axvline(0,color="#999999",linewidth=.8)
        ax.scatter(teams.goals_minus_xg,-teams.goals_against_minus_xga,c=teams.Pts,cmap="viridis",s=75,edgecolors="white")
        for club in ["Real Madrid","Atlético Madrid","Real Sociedad","Levante","Mallorca"]:
            row=teams.loc[teams.Squad==club]
            if not row.empty:
                ax.annotate(club,(row.goals_minus_xg.iloc[0],-row.goals_against_minus_xga.iloc[0]),xytext=(5,5),textcoords="offset points",fontsize=9)
        ax.set(title="Actual goals compared with expected goals",xlabel="Goals scored minus xG",ylabel="xGA minus goals conceded")
        fig.text(.12,.015,"Positive values indicate more goals scored or fewer conceded than the recorded expectation. 19 supplied clubs.",fontsize=9)
        fig.tight_layout(rect=[0,.05,1,1])
        fig.savefig(output/"expected_goals_residuals.png",dpi=160)
        plt.close(fig)

        fig,ax=plt.subplots(figsize=(10,6))
        scatter=ax.scatter(teams.expected_goal_difference,teams.Pts,c=teams.poss,cmap="viridis",s=80,edgecolors="white")
        for club in ["Real Madrid","Barcelona","Real Sociedad","Levante","Alavés"]:
            row=teams.loc[teams.Squad==club]
            if not row.empty:
                ax.annotate(club,(row.expected_goal_difference.iloc[0],row.Pts.iloc[0]),xytext=(6,5),textcoords="offset points",fontsize=9)
        ax.set(title="Expected goal difference and league points",xlabel="xG minus xGA",ylabel="Season points")
        fig.colorbar(scatter,ax=ax,label="Recorded possession (%)")
        fig.text(.12,.015,"Descriptive association in a single season and a 19-team subset.",fontsize=10)
        fig.tight_layout(rect=[0,.04,1,1])
        fig.savefig(output/"points_and_chance_quality.png",dpi=160)
        plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=SOURCE)
    parser.add_argument("--output",type=Path,default=Path("results"))
    args=parser.parse_args()
    teams,_=analyse(load_data(args.input),args.output)
    charts(teams,args.output)
    portfolio_overview(teams,args.output)
