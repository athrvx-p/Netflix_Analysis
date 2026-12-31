# Netflix Catalog Analysis

An end-to-end Python data analysis project for the Auspify Technologies internship task list. The project cleans the supplied Netflix catalog, produces charts and summary tables, and includes an interactive browser dashboard.

## Results at a glance

| Metric | Result |
| --- | ---: |
| Unique titles | 8,790 |
| Movies | 6,126 |
| TV shows | 2,664 |
| Movie share | 69.7% |
| Leading country | United States (3,240 titles) |
| Most represented release year | 2018 (1,146 titles) |

![Content type distribution](results/charts/content_type.png)

## Tasks completed

| Task | Deliverable |
| --- | --- |
| 1. Data cleaning and preparation | [Cleaned dataset](results/data/netflix_cleaned.csv), normalized fields and derived duration columns |
| 2. Content type dashboard | [Content counts](results/data/content_type.csv), [chart](results/charts/content_type.png) |
| 3. Country-wise analysis | [Country counts](results/data/countries.csv), [chart](results/charts/countries.png) |
| 4. Release-year trends | [Yearly counts](results/data/release_years.csv), [chart](results/charts/release_years.png) |
| 5. Rating and genre analysis | [Ratings](results/data/ratings.csv), [genres](results/data/genres.csv), [rating chart](results/charts/ratings.png), [genre chart](results/charts/genres.png) |
| 6. Business insights report | [Executive report](results/insights.md), [interactive dashboard](results/dashboard.html) |

## Run locally

Use Python 3.10 or newer. From the project directory, create and activate a virtual environment, then install dependencies.

Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/analyze.py
python -m unittest discover -s tests -v
```

macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/analyze.py
python -m unittest discover -s tests -v
```

Open `results/dashboard.html` in a browser. It works offline. GitHub displays HTML source in the repository, so use GitHub Pages to host the interactive page. The same page is included at `docs/index.html`. In repository Settings → Pages, choose Deploy from a branch, then select the main branch and /docs folder. After publishing, GitHub shows the site address.

To regenerate results using another compatible CSV, run `python src/analyze.py --input path/to/file.csv --output results`. After regenerating, copy `results/dashboard.html` to `docs/index.html` to update the hosted version.

## Project structure

```text
data/raw/netflix.csv       Supplied source data
src/analyze.py             Cleaning, analysis, charts and report generation
src/dashboard.html         Dashboard template
tests/test_analysis.py     Automated checks
results/data/              Cleaned data and summary tables
results/charts/            Chart images
results/insights.md        Business insights and limitations
results/dashboard.html     Offline dashboard
docs/index.html            GitHub Pages entry point
```

## Methodology and limitations

- Whitespace is trimmed, duplicate IDs are removed, and `Not Given` values become missing values.
- Dates and release years are parsed. Duration is separated into a numeric value and a unit.
- Countries and genre labels are split on commas. A title can contribute to multiple groups.
- Release year describes the original release. It differs from the date the title was added to Netflix.
- Catalog counts cannot establish viewing popularity, revenue, demand or production volume. Recommendations require additional business data.

## Data source

The source CSV was supplied with the Auspify task materials. Its original publisher and reuse terms were not provided. Confirm the applicable terms before reusing or redistributing it beyond this project.

