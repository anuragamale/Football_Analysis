# Football Player Performance Analytics Dashboard — Implementation Plan

## Top-Level Overview

**Goal:** Build a portfolio-quality, interactive football (soccer) analytics dashboard using Python and Streamlit that lets users explore, filter, and compare player and team statistics from a reproducible synthetic dataset.

**Scope:** Four deliverables — `football_players.csv`, `app.py`, `requirements.txt`, and `README.md` — all living in the project root. Everything runs locally with a single `streamlit run app.py` command and is deployable to Streamlit Community Cloud.

**Approach:** Generate synthetic data first, then build the Streamlit app around it in clearly separated logical sections (data loading, sidebar filters, Overview page, Player Analysis page, Team Analysis page, Position Analysis page). All KPIs are computed from the filtered DataFrame at runtime; nothing is hardcoded.

**Confirmed Design Decisions:**
- Single `app.py` file (no sub-modules).
- Seasons: 2022-23, 2023-24, 2024-25.
- 8 realistic football-style club names: Arsenal FC, Chelsea FC, Liverpool FC, Manchester City, Manchester United, Tottenham Hotspur, Newcastle United, Aston Villa.
- Player comparison on Player Analysis page uses a grouped bar chart (not radar).
- Data table + CSV download appear at the bottom of every page.

---

## Dataset Schema

File: `football_players.csv`

| Column | Type | Description |
|---|---|---|
| `player_id` | int | Unique player identifier |
| `player_name` | str | Full name (synthetic) |
| `team` | str | Club name (8 synthetic clubs) |
| `position` | str | GK / DEF / MID / FWD |
| `season` | str | 2022-23, 2023-24, or 2024-25 |
| `age` | int | 18–36 |
| `matches_played` | int | 1–38 |
| `minutes_played` | int | matches_played × ~85 min average |
| `goals` | int | Position-realistic range |
| `assists` | int | Position-realistic range |
| `shots` | int | goals × ~4–8 |
| `shots_on_target` | int | shots × ~40–60 % |
| `pass_accuracy` | float | 60–95 % (higher for GK/DEF) |
| `dribbles` | int | Position-realistic range |
| `yellow_cards` | int | 0–10 |
| `red_cards` | int | 0–3 |
| `rating` | float | 5.0–9.5 (weighted composite) |

**Row count:** 100 unique players × 3 seasons = 300 rows.
**Seed:** `numpy.random.seed(42)` — fully reproducible.
**Label:** A `NOTE` header comment in the CSV and a visible banner in the app mark all data as synthetic.

---

## KPI Calculations (Overview Page)

All computed on the sidebar-filtered DataFrame:

| KPI Card | Formula |
|---|---|
| Total Players | `df['player_id'].nunique()` |
| Total Goals | `df['goals'].sum()` |
| Total Assists | `df['assists'].sum()` |
| Total Minutes Played | `df['minutes_played'].sum()` |
| Average Player Rating | `df['rating'].mean()` rounded to 2 dp |

---

## Chart Choices

| Page | Chart | Library | Reasoning |
|---|---|---|---|
| Overview | KPI metric cards | Streamlit `st.metric` | Instant visual summary |
| Overview | Top 10 scorers bar chart | Plotly Express | Ranked comparison |
| Overview | Goals distribution histogram | Plotly Express | Shape of scoring distribution |
| Player Analysis | Goals vs Assists scatter | Plotly Express | Correlation; bubble size = minutes played |
| Player Analysis | Shots vs Goals scatter | Plotly Express | Efficiency view; color = position |
| Player Analysis | Side-by-side radar / bar comparison | Plotly Graph Objects | Multi-stat player comparison |
| Team Analysis | Team goals grouped bar | Plotly Express | Cross-team comparison |
| Team Analysis | Team assists grouped bar | Plotly Express | Cross-team comparison |
| Team Analysis | Player count per team pie/donut | Plotly Express | Squad composition |
| Position Analysis | Avg stats by position bar | Plotly Express | Role benchmarks |
| Position Analysis | Rating distribution box plot | Plotly Express | Spread and outliers per position |

---

## Project Structure

```
football analysis/
├── app.py                  # Single-file Streamlit application
├── football_players.csv    # Synthetic dataset (300 rows)
├── requirements.txt        # Pinned dependencies
└── README.md               # Setup, run, and deploy instructions
```

---

## Sub-Tasks

---

### Sub-Task 1 — Generate the Synthetic Dataset (`football_players.csv`)

**Intent:** Create the CSV file that every other sub-task depends on. The data must be realistic enough to produce meaningful charts but clearly labelled as synthetic.

**Expected Outcomes:**
- `football_players.csv` exists in the project root with exactly 300 rows (100 players × 3 seasons) and the 17 columns listed in the schema above.
- Values are within the realistic ranges described in the schema.
- `numpy.random.seed(42)` is used so the file is reproducible.
- A comment line at the top of the CSV reads: `# SYNTHETIC DATA — not real football statistics`

**Todo List:**
1. Write a standalone Python script (or inline generation block) that imports `numpy` and `pandas`.
2. Define lists for 8 team names and realistic player name components.
3. Assign each of 100 player IDs a fixed team, position, age, and name.
4. For each player × season combination, sample per-season stats using position-specific ranges (GK scores fewer goals than FWD, etc.).
5. Compute `rating` as a weighted composite of normalised `goals`, `assists`, `pass_accuracy`, and `minutes_played`.
6. Write to `football_players.csv` with the comment header.

**Relevant Context:** This file is consumed by `app.py`'s `load_data()` function (Sub-Task 2). No other files depend on it directly.

**Status:** [x] done

---

### Sub-Task 2 — Application Shell, Data Loading & Sidebar Filters (`app.py` — skeleton)

**Intent:** Set up the Streamlit app structure, load and cache the CSV, apply the global dark football theme, build the sidebar filter widgets, and expose the filtered DataFrame that all pages consume.

**Expected Outcomes:**
- `app.py` exists and runs without errors (`streamlit run app.py`).
- Page title is "⚽ Football Analytics Dashboard"; favicon is the football emoji.
- Custom CSS (dark background `#0e1117`, pitch-green accent `#00ff87`, card styling) is injected via `st.markdown`.
- `load_data()` is a `@st.cache_data`-decorated function that reads `football_players.csv`, skips the comment header, and returns a DataFrame.
- Missing-value handling: rows with null `goals`, `assists`, or `rating` are dropped with a warning.
- Sidebar contains: Season multi-select, Team multi-select, Position multi-select, Player search text input.
- Filtered DataFrame is derived from sidebar state and passed to all page sections.
- A synthetic-data disclaimer banner is shown at the top of every page.
- Navigation is implemented with `st.sidebar.radio` (Overview / Player Analysis / Team Analysis / Position Analysis).

**Todo List:**
1. Create `app.py` with page config (`st.set_page_config`).
2. Define and inject the custom CSS block.
3. Write `load_data()` with `@st.cache_data`, comment-skip, and null-handling.
4. Build sidebar: season, team, position filters (multi-select with "All" default), player search (text input).
5. Derive `filtered_df` by chaining `.isin()` and `.str.contains()` filters.
6. Add guard: if `filtered_df` is empty, show `st.warning` and `st.stop()`.
7. Add navigation radio in sidebar; store chosen page in `page` variable.
8. Add synthetic data banner.

**Relevant Context:** Depends on Sub-Task 1 (CSV must exist). All later sub-tasks (3–6) depend on `filtered_df` produced here.

**Status:** [x] done

---

### Sub-Task 3 — Overview Page

**Intent:** Give users an instant high-level summary of the filtered dataset through KPI metric cards and two charts.

**Expected Outcomes:**
- Five `st.metric` cards displayed in a `st.columns(5)` row: Total Players, Total Goals, Total Assists, Total Minutes Played, Avg Rating.
- A horizontal bar chart of the top-10 goal scorers (aggregated across selected seasons).
- A histogram of goals distribution across all filtered players.
- All values computed dynamically from `filtered_df`.

**Todo List:**
1. Define `show_overview(df)` function.
2. Compute the five KPI values from `df`.
3. Render five columns and place one `st.metric` in each.
4. Aggregate goals per player; sort descending; take top 10; render Plotly Express bar chart.
5. Render Plotly Express histogram for goals distribution.
6. Apply consistent dark chart theme (`template="plotly_dark"`) and green accent color to all charts.

**Relevant Context:** Called from `app.py` main block when `page == "Overview"`. Uses `filtered_df`.

**Status:** [x] done

---

### Sub-Task 4 — Player Analysis Page

**Intent:** Enable deep per-player exploration: scatter plots that reveal scoring efficiency and a side-by-side stat comparison for any two selected players.

**Expected Outcomes:**
- Goals vs Assists scatter plot (bubble size proportional to `minutes_played`, color = position).
- Shots vs Goals scatter plot (color = position, trendline shown).
- Player comparison widget: two dropdowns to select any two players; a grouped bar chart compares their key stats (goals, assists, shots_on_target, pass_accuracy, rating).
- All charts use `plotly_dark` template and green accents.

**Todo List:**
1. Define `show_player_analysis(df)` function.
2. Aggregate stats per player across seasons for scatter plots.
3. Render Goals vs Assists scatter (`px.scatter`) with hover data showing name, team, position.
4. Render Shots vs Goals scatter with `trendline="ols"`.
5. Add two `st.selectbox` widgets for player A and player B selection.
6. Compute per-player aggregated stats for selected players.
7. Render a grouped bar chart comparing the two players across six stats.

**Relevant Context:** Called when `page == "Player Analysis"`. Uses `filtered_df`.

**Status:** [x] done

---

### Sub-Task 5 — Team Analysis Page

**Intent:** Provide club-level insights showing which teams score most, create most assists, and how squad sizes compare.

**Expected Outcomes:**
- Grouped bar chart of total goals per team (bars grouped by season if multiple seasons selected).
- Grouped bar chart of total assists per team.
- Donut chart showing player count per team in the filtered dataset.
- A summary table (st.dataframe) with one row per team: total goals, total assists, avg rating, player count.

**Todo List:**
1. Define `show_team_analysis(df)` function.
2. Aggregate totals by team (and season) for goals and assists.
3. Render goals bar chart with `px.bar`, color-coded by season.
4. Render assists bar chart with `px.bar`, color-coded by season.
5. Compute player count per team; render donut chart with `px.pie(hole=0.4)`.
6. Build and display summary table with `st.dataframe`.

**Relevant Context:** Called when `page == "Team Analysis"`. Uses `filtered_df`.

**Status:** [x] done

---

### Sub-Task 6 — Position Analysis Page

**Intent:** Benchmark positional groups against each other to show how GKs, DEFs, MIDs, and FWDs compare across key metrics.

**Expected Outcomes:**
- Grouped bar chart of average goals, assists, pass_accuracy, and dribbles by position.
- Box plot of rating distribution by position.
- Stat averages table (one row per position).

**Todo List:**
1. Define `show_position_analysis(df)` function.
2. Group by position; compute means.
3. Melt to long format; render grouped bar chart with `px.bar`.
4. Render box plot of rating by position with `px.box`.
5. Display position summary table with `st.dataframe`.

**Relevant Context:** Called when `page == "Position Analysis"`. Uses `filtered_df`.

**Status:** [x] done

---

### Sub-Task 7 — Searchable Player Stats Table & CSV Download

**Intent:** Give power users raw data access with a searchable table and a one-click CSV export of whatever is currently filtered.

**Expected Outcomes:**
- A searchable, sortable `st.dataframe` (or `st.data_editor` in read-only mode) showing the full filtered dataset.
- Column order is user-friendly: name, team, position, season first; stats after.
- A `st.download_button` generates a UTF-8 CSV of `filtered_df` on click.
- This section appears at the bottom of every page (not only Overview).

**Todo List:**
1. Define `show_data_table(df)` function.
2. Reorder columns for readability.
3. Render `st.dataframe` with `use_container_width=True`.
4. Convert `filtered_df` to CSV bytes with `df.to_csv(index=False).encode("utf-8")`.
5. Render `st.download_button` with filename `football_stats_export.csv`.
6. Call `show_data_table(filtered_df)` at the bottom of each page section.

**Relevant Context:** Called at the bottom of every page handler. Uses `filtered_df`.

**Status:** [x] done

---

### Sub-Task 8 — `requirements.txt` and `README.md`

**Intent:** Make the project immediately runnable by anyone who clones it and deployable to Streamlit Community Cloud.

**Expected Outcomes:**
- `requirements.txt` lists exact packages: `streamlit`, `pandas`, `numpy`, `plotly`.
- `README.md` contains: project description, feature list, dataset schema summary, local run instructions (`pip install -r requirements.txt` → `streamlit run app.py`), Streamlit Cloud deploy instructions, and a note that all data is synthetic.

**Todo List:**
1. Create `requirements.txt` with four pinned dependencies.
2. Create `README.md` with all sections listed above.

**Relevant Context:** No code dependency; can be written in parallel with any other sub-task.

**Status:** [x] done

---

## Implementation Order

Sub-tasks are designed to be implemented in this sequence, as each feeds the next:

```
Sub-Task 1 (CSV)
    → Sub-Task 2 (Shell + Filters)
        → Sub-Task 3 (Overview)
        → Sub-Task 4 (Player Analysis)
        → Sub-Task 5 (Team Analysis)
        → Sub-Task 6 (Position Analysis)
        → Sub-Task 7 (Table + Download)
Sub-Task 8 (requirements.txt + README) — independent, last
```

Sub-tasks 3–7 can all reference the same `app.py` file sequentially; each adds its own page function and one call in the main routing block.
