"""Time-series skill demand & market trend analysis using Pandas & NumPy."""
from typing import Any, Dict, List
import numpy as np
import pandas as pd


def analyze_skill_trends(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Compute top skills, monthly time-series trends, emerging skills, and industry/location summaries.
    records: list of dicts with keys:
      skill_name, category_name, industry, location, period_month, job_postings_count, avg_salary, growth_rate
    """
    if not records:
        return {
            "top_skills": [],
            "time_series": [],
            "emerging_skills": [],
            "by_industry": [],
            "by_location": [],
        }

    df = pd.DataFrame(records)
    df["job_postings_count"] = pd.to_numeric(df["job_postings_count"], errors="coerce").fillna(0)
    df["avg_salary"] = pd.to_numeric(df["avg_salary"], errors="coerce")

    top_df = (
        df.groupby("skill_name", as_index=False)
        .agg(
            total_postings=("job_postings_count", "sum"),
            avg_salary=("avg_salary", "mean"),
            avg_growth=("growth_rate", "mean"),
        )
        .sort_values("total_postings", ascending=False)
        .head(10)
    )
    top_skills = [
        {
            "skill": row["skill_name"],
            "postings": int(row["total_postings"]),
            "avg_salary": int(round(row["avg_salary"])) if pd.notna(row["avg_salary"]) else None,
            "growth_rate": round(float(row["avg_growth"] or 0.0), 1),
        }
        for _, row in top_df.iterrows()
    ]

    # Monthly trend for top 5 skills
    top5_names = [x["skill"] for x in top_skills[:5]]
    months = sorted(df["period_month"].dropna().unique().tolist())
    ts_df = df[df["skill_name"].isin(top5_names)]
    pivoted = (
        ts_df.pivot_table(
            index="period_month",
            columns="skill_name",
            values="job_postings_count",
            aggfunc="sum",
            fill_value=0,
        )
        .reindex(months, fill_value=0)
    )
    time_series = []
    for month in pivoted.index:
        point = {"period": month}
        for s_name in top5_names:
            point[s_name] = int(pivoted.loc[month, s_name]) if s_name in pivoted.columns else 0
        time_series.append(point)

    # Emerging skills calculated by comparing second half vs first half of period
    emerging_skills = []
    if len(months) >= 2:
        mid = len(months) // 2
        early_months = set(months[:mid])
        late_months = set(months[mid:])
        for skill_name, grp in df.groupby("skill_name"):
            early_sum = float(grp[grp["period_month"].isin(early_months)]["job_postings_count"].sum())
            late_sum = float(grp[grp["period_month"].isin(late_months)]["job_postings_count"].sum())
            if early_sum > 0:
                pct_change = ((late_sum - early_sum) / early_sum) * 100.0
            else:
                pct_change = float(np.mean(grp["growth_rate"])) if len(grp) else 0.0
            emerging_skills.append(
                {
                    "skill": skill_name,
                    "early_postings": int(early_sum),
                    "recent_postings": int(late_sum),
                    "growth_pct": round(pct_change, 1),
                }
            )
        emerging_skills.sort(key=lambda x: x["growth_pct"], reverse=True)
        emerging_skills = emerging_skills[:8]

    ind_df = (
        df.groupby("industry", as_index=False)["job_postings_count"]
        .sum()
        .sort_values("job_postings_count", ascending=False)
        .head(8)
    )
    by_industry = [
        {"industry": r["industry"] or "General", "postings": int(r["job_postings_count"])}
        for _, r in ind_df.iterrows()
    ]

    loc_df = (
        df.groupby("location", as_index=False)
        .agg(postings=("job_postings_count", "sum"), avg_salary=("avg_salary", "mean"))
        .sort_values("postings", ascending=False)
        .head(8)
    )
    by_location = [
        {
            "location": r["location"] or "Remote",
            "postings": int(r["postings"]),
            "avg_salary": int(round(r["avg_salary"])) if pd.notna(r["avg_salary"]) else None,
        }
        for _, r in loc_df.iterrows()
    ]

    return {
        "top_skills": top_skills,
        "time_series": time_series,
        "time_series_skills": top5_names,
        "emerging_skills": emerging_skills,
        "by_industry": by_industry,
        "by_location": by_location,
    }
