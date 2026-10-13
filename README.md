# ⚽ Football Player Performance Analytics Dashboard

![Python](https://img.shields.io/badge/Python-3.9%2B-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-red) ![Plotly](https://img.shields.io/badge/Plotly-5.18%2B-purple) ![License](https://img.shields.io/badge/License-MIT-green)

An interactive, multi-page football (soccer) analytics dashboard built with Python and Streamlit. It lets you explore, filter, and compare player and team statistics across three seasons of synthetic data — all runnable locally with a single command or deployable to Streamlit Community Cloud in minutes.

> **⚠️ Data Notice**
>
> **ALL data in this project is 100% synthetic and was procedurally generated for demonstration purposes only. It does not represent, reference, or approximate real football statistics, real players, or real clubs. This project is intended solely for portfolio and demonstration use.**

---

## ✨ Features

- **Season filtering** — filter all views by one or more seasons (2022-23, 2023-24, 2024-25)
- **Team & position filters** — narrow the dataset to any combination of clubs and positional groups
- **Player search** — find any player instantly with a live text search
- **Overview KPI cards** — five at-a-glance metrics (total players, goals, assists, minutes, avg rating)
- **Top scorers bar chart** — ranked view of the top 10 goal scorers in the filtered selection
- **Goals vs Assists scatter** — correlation chart with bubble size scaled to minutes played
- **Shots vs Goals scatter** — shooting efficiency view with an OLS trendline per position
- **Side-by-side player comparison** — select any two players and compare six stats in a grouped bar chart
- **Team analysis** — goals and assists grouped bars per club, squad composition donut chart, and a team summary table
- **Position analysis** — average stats benchmark bar chart and rating distribution box plot across GK / DEF / MID / FWD

---

## 📁 Project Structure

```
football analysis/
├── app.py                  # Single-file Streamlit application (all pages + data loading)
├── football_players.csv    # Synthetic dataset — 300 rows, 17 columns (100 players × 3 seasons)
├── requirements.txt        # Pinned Python dependencies
└── README.md               # This file — setup, run, and deploy instructions
```

---

## 📊 Dataset Schema

File: `football_players.csv` — 300 rows · 17 columns · `numpy.random.seed(42)`

| Column | Type | Description |
|---|---|---|
| `player_id` | int | Unique player identifier (1–100) |
| `player_name` | str | Full synthetic name |
| `team` | str | Club name — one of 8 synthetic clubs |
| `position` | str | GK / DEF / MID / FWD |
| `season` | str | 2022-23, 2023-24, or 2024-25 |
| `age` | int | Player age (18–36) |
| `matches_played` | int | Matches played in the season (1–38) |
| `minutes_played` | int | Approx. matches × 85 min average |
| `goals` | int | Goals scored — position-realistic range |
| `assists` | int | Assists — position-realistic range |
| `shots` | int | Total shots (goals × ~4–8) |
| `shots_on_target` | int | Shots on target (shots × ~40–60 %) |
| `pass_accuracy` | float | Pass accuracy % (60–95, higher for GK/DEF) |
| `dribbles` | int | Successful dribbles — position-realistic |
| `yellow_cards` | int | Yellow cards (0–10) |
| `red_cards` | int | Red cards (0–3) |
| `rating` | float | Weighted composite rating (5.0–9.5) |

---

## 🚀 Quick Start (Local)

1. **Clone or download** this repository to your machine:

   ```bash
   git clone https://github.com/your-username/football-analysis.git
   cd football-analysis
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app:**

   ```bash
   streamlit run app.py
   ```

4. **Open your browser** at [http://localhost:8501](http://localhost:8501) — the dashboard loads automatically.

---

## ☁️ Deploy to Streamlit Community Cloud

1. **Push the project to a GitHub repository** (all four files: `app.py`, `football_players.csv`, `requirements.txt`, `README.md`).

2. **Go to** [share.streamlit.io](https://share.streamlit.io) and sign in with your GitHub account.

3. Click **"New app"**, connect your GitHub account, select the repository and branch, then set the **Main file path** to `app.py`.

4. Click **"Deploy"** — Streamlit Community Cloud installs dependencies from `requirements.txt` and publishes the app at a public URL automatically.

---

## 🛠️ Tech Stack

| Technology | Version | Role |
|---|---|---|
| Python | 3.9+ | Runtime language |
| Streamlit | ≥ 1.32.0 | Web app framework & UI components |
| Pandas | ≥ 2.0.0 | Data loading, filtering, and aggregation |
| NumPy | ≥ 1.24.0 | Synthetic data generation; reproducible seed |
| Plotly | ≥ 5.18.0 | Interactive charts (Express + Graph Objects) |
| SciPy | ≥ 1.11.0 | OLS trendline computation for scatter charts |

---

## 📸 Pages Overview

| Page | Description |
|---|---|
| **Overview** | High-level KPI cards, top-10 scorer bar chart, and goals distribution histogram for the current filter selection |
| **Player Analysis** | Goals vs Assists and Shots vs Goals scatter plots, plus a side-by-side stat comparison for any two selected players |
| **Team Analysis** | Goals and assists grouped bars by club and season, squad size donut chart, and a per-team summary table |
| **Position Analysis** | Average stat benchmarks across GK/DEF/MID/FWD, rating distribution box plot, and a positional averages table |

---

## 📄 License

This project is released under the [MIT License](https://opensource.org/licenses/MIT).  
Feel free to use, modify, and distribute it for any purpose. Attribution appreciated but not required.

# Fotball_Analysis
