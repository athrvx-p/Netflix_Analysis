"""Reproducible Netflix catalog analysis for the Auspify task list."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {"show_id", "type", "title", "director", "country", "date_added",
            "release_year", "rating", "duration", "listed_in"}


def clean_data(raw: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED - set(raw.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    data = raw.copy()
    for col in data.select_dtypes(include=["object", "string"]).columns:
        data[col] = data[col].astype("string").str.strip().replace("", pd.NA)
    data = data.drop_duplicates().drop_duplicates(subset="show_id", keep="first")
    data["type"] = data["type"].str.casefold().map({"movie": "Movie", "tv show": "TV Show"})
    if data["type"].isna().any() or data["show_id"].isna().any():
        raise ValueError("Every record needs a show_id and a recognized type")
    for col in ["director", "country", "rating", "listed_in"]:
        data[col] = data[col].replace("Not Given", pd.NA)
    data["rating"] = data["rating"].str.upper()
    data["date_added"] = pd.to_datetime(data["date_added"], format="mixed", errors="coerce")
    data["release_year"] = pd.to_numeric(data["release_year"], errors="coerce").astype("Int64")
    duration = data["duration"].str.extract(r"^(\d+)\s*(min|seasons?)$", flags=re.I)
    data["duration_value"] = pd.to_numeric(duration[0], errors="coerce").astype("Int64")
    data["duration_unit"] = duration[1].str.lower().map(
        {"min": "minutes", "season": "seasons", "seasons": "seasons"})
    data["added_year"] = data["date_added"].dt.year.astype("Int64")
    return data.reset_index(drop=True)


def counts(data: pd.DataFrame, column: str, split: bool = False) -> pd.DataFrame:
    values = data[column].dropna()
    if split:
        values = values.str.split(",").explode().str.strip()
        values = values[values.ne("")]
    result = values.value_counts().rename_axis(column).reset_index(name="titles")
    return result.sort_values(["titles", column], ascending=[False, True]).reset_index(drop=True)


def tables(data: pd.DataFrame) -> dict[str, pd.DataFrame]:
    yearly = data.dropna(subset=["release_year"]).groupby("release_year").size().rename("titles").reset_index()
    ratings = data.dropna(subset=["rating"]).groupby(["rating", "type"]).size().unstack(fill_value=0)
    ratings = ratings.reindex(columns=["Movie", "TV Show"], fill_value=0)
    ratings["total"] = ratings.sum(axis=1)
    ratings = ratings.sort_values("total", ascending=False).reset_index()
    return {
        "content_type": counts(data, "type"),
        "countries": counts(data, "country", True),
        "release_years": yearly,
        "ratings": ratings,
        "genres": counts(data, "listed_in", True),
    }


def draw_chart(frame: pd.DataFrame, label: str, title: str, path: Path,
               line: bool = False, limit: int = 10) -> None:
    plt.style.use("default")
    fig, ax = plt.subplots(figsize=(10, 5.5), layout="constrained")
    fig.patch.set_facecolor("#101b30")
    ax.set_facecolor("#101b30")
    if line:
        ax.plot(frame[label].astype(int), frame["titles"], color="#39d4bf", linewidth=2.5)
        ax.set_xlabel("Release year", color="white")
        ax.set_ylabel("Titles", color="white")
    else:
        subset = frame.head(limit).iloc[::-1]
        ax.barh(subset[label].astype(str), subset["titles"], color="#39d4bf")
        ax.set_xlabel("Titles", color="white")
    ax.set_title(title, color="white", fontsize=16, loc="left", pad=15)
    ax.tick_params(colors="white")
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(axis="y" if line else "x", alpha=.15)
    ax.set_axisbelow(True)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def make_report(data: pd.DataFrame, summary: dict[str, pd.DataFrame]) -> str:
    types = data["type"].value_counts()
    countries = summary["countries"]
    genres = summary["genres"]
    years = summary["release_years"]
    peak = years.loc[years["titles"].idxmax()]
    return f"""# Netflix catalog business insights

## Executive summary

- The supplied catalog contains **{len(data):,}** unique titles.
- Movies account for **{types.get('Movie', 0):,}** titles ({types.get('Movie', 0)/len(data):.1%}); TV shows account for **{types.get('TV Show', 0):,}**.
- **{countries.iloc[0]['country']}** has the most country-associated titles ({int(countries.iloc[0]['titles']):,}).
- The most frequent genre label is **{genres.iloc[0]['listed_in']}** ({int(genres.iloc[0]['titles']):,} titles).
- **{int(peak['release_year'])}** is the most represented release year ({int(peak['titles']):,} titles).

## Recommendations

1. Review the movie-heavy catalog alongside viewing and retention data before changing the movie/series mix.
2. Examine opportunities in less-represented markets using local demand and licensing data.
3. Use genre and rating distributions to plan audience-specific catalog reviews.

## Data quality and limitations

- Missing country: {data['country'].isna().sum():,}; missing rating: {data['rating'].isna().sum():,}; missing director: {data['director'].isna().sum():,}.
- Countries and genres are comma-separated. Each title counts once per listed country or genre, so totals can exceed the number of titles.
- Release year describes the title's release, not its Netflix addition date. Recent years can be incomplete.
- These are catalog counts. The dataset does not measure viewing, revenue, demand, or production volume.
"""


def run(input_path: Path, output: Path) -> None:
    raw = pd.read_csv(input_path)
    data = clean_data(raw)
    summary = tables(data)
    output.mkdir(parents=True, exist_ok=True)
    data_dir = output / "data"
    chart_dir = output / "charts"
    data_dir.mkdir(exist_ok=True)
    chart_dir.mkdir(exist_ok=True)
    data.to_csv(data_dir / "netflix_cleaned.csv", index=False)
    for name, frame in summary.items():
        frame.to_csv(data_dir / f"{name}.csv", index=False)
    for name, label, title in [
        ("content_type", "type", "Content type distribution"),
        ("countries", "country", "Top countries by associated titles"),
        ("genres", "listed_in", "Top genre labels"),
    ]:
        draw_chart(summary[name], label, title, chart_dir / f"{name}.png")
    draw_chart(summary["release_years"], "release_year", "Titles by release year",
               chart_dir / "release_years.png", line=True)
    rating_chart = summary["ratings"].rename(columns={"rating": "label", "total": "titles"})
    draw_chart(rating_chart, "label", "Top content ratings", chart_dir / "ratings.png")
    (output / "insights.md").write_text(make_report(data, summary), encoding="utf-8")
    payload = {
        "types": summary["content_type"].to_dict("records"),
        "countries": summary["countries"].to_dict("records"),
        "genres": summary["genres"].to_dict("records"),
        "ratings": summary["ratings"].to_dict("records"),
        "years": summary["release_years"].to_dict("records"),
    }
    template = (ROOT / "src" / "dashboard.html").read_text(encoding="utf-8")
    (output / "dashboard.html").write_text(
        template.replace("__CATALOG_DATA__", json.dumps(payload, ensure_ascii=True).replace("<", "\\u003c")),
        encoding="utf-8")
    print(f"Analyzed {len(data):,} titles. Results: {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "data/raw/netflix.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    run(args.input, args.output)

