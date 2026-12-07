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



def portfolio_overview(teams, output):
    """A paired-mark season comparison, with signed finishing differences."""
    from matplotlib.lines import Line2D
    ranked=teams.sort_values(["GF","Squad"],ascending=[False,True]).reset_index(drop=True)
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":10,"figure.facecolor":"#fff","axes.facecolor":"#fff","text.color":"#222b37","axes.labelcolor":"#222b37"}):
        fig=plt.figure(figsize=(10.5,10.2))
        grid=fig.add_gridspec(1,2,width_ratios=[3.8,1],left=.23,right=.94,top=.735,bottom=.12,wspace=.20)
        fig.text(.055,.95,"LA LIGA  /  2021–22",fontsize=12,fontweight="bold",color="#8a3c33")
        fig.text(.055,.893,"Goals, chances and finishing",fontsize=27,fontweight="bold")
        fig.text(.055,.853,"Actual goals and recorded expected goals, ordered by goals scored.",fontsize=11,color="#555f6e")
        fig.text(.055,.825,"19 supplied clubs; Athletic Bilbao is not included.",fontsize=10,color="#555f6e")
        ax=fig.add_subplot(grid[0]); delta=fig.add_subplot(grid[1],sharey=ax)
        y=np.arange(len(ranked))
        for i,row in ranked.iterrows():
            if i%2==0:
                for a in (ax,delta):a.axhspan(i-.5,i+.5,color="#f3f5f7",zorder=0)
            ax.plot([row.xG,row.GF],[i,i],color="#a2a9b3",lw=1.8,zorder=2)
        ax.scatter(ranked.xG,y,s=39,facecolors="white",edgecolors="#4d617e",linewidth=1.7,zorder=3)
        ax.scatter(ranked.GF,y,s=32,color="#1d3557",zorder=4)
        ax.set_yticks(y,ranked.Squad);ax.set_ylim(len(y)-.5,-.5);ax.set_xlim(0,max(ranked.GF.max(),ranked.xG.max())*1.07)
        ax.set_title("Season goals",loc="left",fontsize=12,fontweight="bold",pad=12)
        ax.set_xlabel("Goals");ax.grid(axis="x",color="#dfe4ea");ax.set_axisbelow(True)
        handles=[Line2D([0],[0],marker="o",linestyle="",color="#1d3557",label="Actual goals"),Line2D([0],[0],marker="o",linestyle="",markerfacecolor="white",markeredgecolor="#4d617e",label="Expected goals")]
        fig.legend(handles=handles,loc="upper right",bbox_to_anchor=(.94,.815),frameon=False,ncol=2,fontsize=10)
        vals=ranked.goals_minus_xg.to_numpy()
        delta.axvline(0,color="#9da4af",lw=.8,zorder=1)
        delta.barh(y,vals,height=.43,color=["#344e73" if v>=0 else "#a14a3c" for v in vals],zorder=2)
        limit=max(abs(vals))*1.55 or 1
        delta.set_xlim(-limit,limit)
        for i,v in enumerate(vals):
            delta.text(v+limit*.045*(1 if v>=0 else -1),i,f"{v:+.1f}",ha="left" if v>=0 else "right",va="center",fontsize=9,fontweight="bold")
        delta.tick_params(axis="y",left=False,labelleft=False)
        delta.set_title("Goals − xG",loc="left",fontsize=12,fontweight="bold",pad=12)
        delta.set_xlabel("Difference")
        for a in (ax,delta):
            a.tick_params(axis="both",length=0,pad=6)
            for name in ("top","right","left"):a.spines[name].set_visible(False)
            a.spines["bottom"].set_color("#bac2cd")
        fig.text(.055,.045,"Positive differences indicate more goals than the recorded xG estimate, not proof of persistent finishing ability.",fontsize=9,color="#555f6e")
        fig.savefig(Path(output)/"portfolio_overview.png",dpi=160)
        plt.close(fig)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=SOURCE)
    parser.add_argument("--output",type=Path,default=Path("results"))
    args=parser.parse_args()
    teams,_=analyse(load_data(args.input),args.output)
    charts(teams,args.output)
    portfolio_overview(teams,args.output)
