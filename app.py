import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ── 1. Page config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Football Analytics Dashboard",
    page_icon="⚽",
    layout="wide",
)

# ── 2. Custom CSS ─────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* Main background */
    .stApp {
        background-color: #0e1117;
        font-family: system-ui, -apple-system, sans-serif;
    }

    /* Sidebar background */
    [data-testid="stSidebar"] {
        background-color: #12151a;
    }

    /* Metric cards */
    [data-testid="metric-container"] {
        background-color: #1a1d23;
        border-radius: 8px;
        padding: 16px;
    }
    [data-testid="metric-container"] label {
        color: #ffffff !important;
        font-size: 0.85rem;
    }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #00ff87 !important;
        font-size: 1.6rem;
        font-weight: 700;
    }

    /* Section headers */
    h2, h3 {
        border-left: 4px solid #00ff87;
        padding-left: 10px;
        background-color: #13161d;
        border-radius: 0 6px 6px 0;
    }

    /* General text */
    html, body, [class*="css"] {
        color: #e0e0e0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ── 3. Data loading ───────────────────────────────────────────────────────────
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv("football_players.csv", comment="#")
    required_cols = ["goals", "assists", "rating"]
    before = len(df)
    df = df.dropna(subset=required_cols)
    dropped = before - len(df)
    if dropped > 0:
        st.warning(f"{dropped} row(s) were dropped due to missing values in goals, assists, or rating.")
    return df


df = load_data()

# ── 4. Sidebar filters ────────────────────────────────────────────────────────
st.sidebar.title("⚽ Football Analytics")
st.sidebar.markdown("---")

all_seasons = sorted(df["season"].unique().tolist())
all_teams = sorted(df["team"].unique().tolist())
all_positions = ["GK", "DEF", "MID", "FWD"]

selected_seasons = st.sidebar.multiselect(
    "Season",
    options=all_seasons,
    default=all_seasons,
)

selected_teams = st.sidebar.multiselect(
    "Team",
    options=all_teams,
    default=all_teams,
)

selected_positions = st.sidebar.multiselect(
    "Position",
    options=all_positions,
    default=all_positions,
)

player_search = st.sidebar.text_input(
    "Search Player",
    placeholder="Type player name...",
)

# ── Derive filtered_df ────────────────────────────────────────────────────────
filtered_df = df[
    df["season"].isin(selected_seasons)
    & df["team"].isin(selected_teams)
    & df["position"].isin(selected_positions)
]

if player_search.strip():
    filtered_df = filtered_df[
        filtered_df["player_name"].str.contains(player_search.strip(), case=False, na=False)
    ]

if filtered_df.empty:
    st.warning("No players match the current filters. Please adjust your selection.")
    st.stop()

# ── 5. Navigation ─────────────────────────────────────────────────────────────
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigate",
    ["Overview", "Player Analysis", "Team Analysis", "Position Analysis"],
)

# ── 6. Synthetic data banner ──────────────────────────────────────────────────
st.info(
    "⚠️ All data is synthetic and for demonstration purposes only. "
    "It does not represent real football statistics."
)


# ── 7 & 8. Page stubs (placeholder functions) ─────────────────────────────────
def show_overview(df: pd.DataFrame) -> None:
    st.subheader("📊 Season Overview")

    # ── KPI cards ────────────────────────────────────────────────────────────
    total_players = df["player_id"].nunique()
    total_goals = int(df["goals"].sum())
    total_assists = int(df["assists"].sum())
    total_minutes = int(df["minutes_played"].sum())
    avg_rating = round(df["rating"].mean(), 2)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Players", total_players)
    c2.metric("Total Goals", total_goals)
    c3.metric("Total Assists", total_assists)
    c4.metric("Total Minutes Played", f"{total_minutes:,}")
    c5.metric("Avg Player Rating", avg_rating)

    st.markdown("---")

    # ── Charts ───────────────────────────────────────────────────────────────
    col_left, col_right = st.columns(2)

    # Top 10 goal scorers
    top_scorers = (
        df.groupby("player_name", as_index=False)["goals"]
        .sum()
        .sort_values("goals", ascending=False)
        .head(10)
    )
    fig_scorers = px.bar(
        top_scorers,
        x="goals",
        y="player_name",
        orientation="h",
        title="Top 10 Goal Scorers",
        labels={"goals": "Total Goals", "player_name": "Player"},
        color_discrete_sequence=["#00ff87"],
        template="plotly_dark",
    )
    fig_scorers.update_layout(
        plot_bgcolor="#0e1117",
        paper_bgcolor="#0e1117",
        font_color="#e0e0e0",
        yaxis={"categoryorder": "total ascending", "gridcolor": "#2a2d35"},
        xaxis={"gridcolor": "#2a2d35"},
    )
    col_left.plotly_chart(fig_scorers, use_container_width=True)

    # Goals distribution histogram
    fig_hist = px.histogram(
        df,
        x="goals",
        nbins=20,
        title="Goals Distribution",
        labels={"goals": "Goals", "count": "Count"},
        color_discrete_sequence=["#00ff87"],
        template="plotly_dark",
    )
    fig_hist.update_layout(
        plot_bgcolor="#0e1117",
        paper_bgcolor="#0e1117",
        font_color="#e0e0e0",
        xaxis={"gridcolor": "#2a2d35"},
        yaxis={"gridcolor": "#2a2d35"},
    )
    col_right.plotly_chart(fig_hist, use_container_width=True)

    show_data_table(df)


def show_player_analysis(df: pd.DataFrame) -> None:
    st.subheader("🔍 Player Analysis")

    _COLOR_MAP = {"GK": "#636efa", "DEF": "#ef553b", "MID": "#00cc96", "FWD": "#00ff87"}
    _DARK = dict(
        plot_bgcolor="#0e1117",
        paper_bgcolor="#0e1117",
        font_color="#e0e0e0",
    )
    _GRID = dict(gridcolor="#2a2d35")

    # ── Aggregate per player across seasons ──────────────────────────────────
    player_agg = (
        df.groupby("player_name", as_index=False)
        .agg(
            goals=("goals", "sum"),
            assists=("assists", "sum"),
            minutes_played=("minutes_played", "sum"),
            shots=("shots", "sum"),
            shots_on_target=("shots_on_target", "sum"),
            pass_accuracy=("pass_accuracy", "mean"),
            rating=("rating", "mean"),
            team=("team", "first"),
            position=("position", "first"),
        )
    )

    # ── Goals vs Assists scatter ──────────────────────────────────────────────
    fig_ga = px.scatter(
        player_agg,
        x="goals",
        y="assists",
        size="minutes_played",
        color="position",
        color_discrete_map=_COLOR_MAP,
        hover_data=["player_name", "team"],
        title="Goals vs Assists (bubble size = minutes played)",
        labels={"goals": "Goals", "assists": "Assists", "position": "Position"},
    )
    fig_ga.update_layout(
        **_DARK,
        xaxis=_GRID,
        yaxis=_GRID,
    )
    st.plotly_chart(fig_ga, use_container_width=True)

    # ── Shots vs Goals scatter with OLS trendline ────────────────────────────
    fig_sg = px.scatter(
        player_agg,
        x="shots",
        y="goals",
        color="position",
        color_discrete_map=_COLOR_MAP,
        trendline="ols",
        hover_data=["player_name", "team"],
        title="Shots vs Goals (with trendline)",
        labels={"shots": "Shots", "goals": "Goals", "position": "Position"},
    )
    fig_sg.update_layout(
        **_DARK,
        xaxis=_GRID,
        yaxis=_GRID,
    )
    st.plotly_chart(fig_sg, use_container_width=True)

    # ── Head-to-Head Player Comparison ───────────────────────────────────────
    st.subheader("⚔️ Head-to-Head Player Comparison")

    player_names = sorted(df["player_name"].unique().tolist())
    col_a, col_b = st.columns(2)
    with col_a:
        player_a = st.selectbox("Select Player A", options=player_names, index=0)
    with col_b:
        player_b = st.selectbox("Select Player B", options=player_names, index=1)

    stats_cols = ["goals", "assists", "shots_on_target", "pass_accuracy", "rating"]
    stat_labels = ["Goals", "Assists", "Shots on Target", "Pass Accuracy", "Rating"]

    def _player_stats(name: str) -> list:
        sub = df[df["player_name"] == name]
        return [
            sub["goals"].sum(),
            sub["assists"].sum(),
            sub["shots_on_target"].sum(),
            round(sub["pass_accuracy"].mean(), 2),
            round(sub["rating"].mean(), 2),
        ]

    stats_a = _player_stats(player_a)
    stats_b = _player_stats(player_b)

    fig_cmp = go.Figure(
        data=[
            go.Bar(name=player_a, x=stat_labels, y=stats_a, marker_color="#00ff87"),
            go.Bar(name=player_b, x=stat_labels, y=stats_b, marker_color="#636efa"),
        ]
    )
    fig_cmp.update_layout(
        barmode="group",
        title=f"Player Comparison: {player_a} vs {player_b}",
        **_DARK,
        xaxis=_GRID,
        yaxis=_GRID,
        legend=dict(font=dict(color="#e0e0e0")),
    )
    st.plotly_chart(fig_cmp, use_container_width=True)

    show_data_table(df)


def show_team_analysis(df: pd.DataFrame) -> None:
    st.subheader("🏆 Team Analysis")

    _DARK = dict(
        plot_bgcolor="#0e1117",
        paper_bgcolor="#0e1117",
        font_color="#e0e0e0",
    )
    _GRID = dict(gridcolor="#2a2d35")

    # ── Goals & Assists grouped bar charts (side by side) ────────────────────
    team_goals = (
        df.groupby(["team", "season"], as_index=False)["goals"].sum()
    )
    fig_goals = px.bar(
        team_goals,
        x="team",
        y="goals",
        color="season",
        barmode="group",
        title="Goals per Team by Season",
        labels={"goals": "Total Goals", "team": "Team", "season": "Season"},
    )
    fig_goals.update_layout(
        **_DARK,
        xaxis=dict(tickangle=-30, **_GRID),
        yaxis=_GRID,
        legend=dict(font=dict(color="#e0e0e0")),
    )

    team_assists = (
        df.groupby(["team", "season"], as_index=False)["assists"].sum()
    )
    fig_assists = px.bar(
        team_assists,
        x="team",
        y="assists",
        color="season",
        barmode="group",
        title="Assists per Team by Season",
        labels={"assists": "Total Assists", "team": "Team", "season": "Season"},
    )
    fig_assists.update_layout(
        **_DARK,
        xaxis=dict(tickangle=-30, **_GRID),
        yaxis=_GRID,
        legend=dict(font=dict(color="#e0e0e0")),
    )

    col_goals, col_assists = st.columns(2)
    col_goals.plotly_chart(fig_goals, use_container_width=True)
    col_assists.plotly_chart(fig_assists, use_container_width=True)

    # ── Player count donut chart (centred) ───────────────────────────────────
    player_counts = (
        df.groupby("team")["player_id"]
        .nunique()
        .reset_index()
        .rename(columns={"player_id": "player_count"})
    )
    fig_donut = px.pie(
        player_counts,
        names="team",
        values="player_count",
        hole=0.4,
        title="Player Count per Team",
    )
    fig_donut.update_layout(
        **_DARK,
        legend=dict(font=dict(color="#e0e0e0")),
    )
    _, col_donut, _ = st.columns([1, 2, 1])
    col_donut.plotly_chart(fig_donut, use_container_width=True)

    # ── Team summary table ───────────────────────────────────────────────────
    st.subheader("📋 Team Summary")
    team_summary = (
        df.groupby("team")
        .agg(
            Total_Goals=("goals", "sum"),
            Total_Assists=("assists", "sum"),
            Avg_Rating=("rating", "mean"),
            Player_Count=("player_id", "nunique"),
            Matches_Played=("matches_played", "sum"),
        )
        .reset_index()
    )
    team_summary["Avg_Rating"] = team_summary["Avg_Rating"].round(2)
    team_summary = team_summary.sort_values("Total_Goals", ascending=False).reset_index(drop=True)
    team_summary.columns = ["Team", "Total Goals", "Total Assists", "Avg Rating", "Player Count", "Matches Played"]
    st.dataframe(team_summary, use_container_width=True)

    show_data_table(df)


def show_position_analysis(df: pd.DataFrame) -> None:
    st.subheader("📐 Position Analysis")

    _COLOR_MAP = {"GK": "#636efa", "DEF": "#ef553b", "MID": "#00cc96", "FWD": "#00ff87"}
    _DARK = dict(
        plot_bgcolor="#0e1117",
        paper_bgcolor="#0e1117",
        font_color="#e0e0e0",
    )
    _GRID = dict(gridcolor="#2a2d35")

    # ── Avg stats by position grouped bar chart ──────────────────────────────
    pos_means = (
        df.groupby("position", as_index=False)
        .agg(
            goals=("goals", "mean"),
            assists=("assists", "mean"),
            pass_accuracy=("pass_accuracy", "mean"),
            dribbles=("dribbles", "mean"),
        )
    )
    long_df = pd.melt(
        pos_means,
        id_vars="position",
        value_vars=["goals", "assists", "pass_accuracy", "dribbles"],
        var_name="Metric",
        value_name="Value",
    )
    fig_bar = px.bar(
        long_df,
        x="Metric",
        y="Value",
        color="position",
        barmode="group",
        color_discrete_map=_COLOR_MAP,
        title="Average Stats by Position",
        labels={"Value": "Average Value", "Metric": "Metric", "position": "Position"},
    )
    fig_bar.update_layout(
        **_DARK,
        xaxis=_GRID,
        yaxis=_GRID,
        legend=dict(font=dict(color="#e0e0e0")),
    )

    # ── Rating distribution box plot ─────────────────────────────────────────
    fig_box = px.box(
        df,
        x="position",
        y="rating",
        color="position",
        color_discrete_map=_COLOR_MAP,
        title="Player Rating Distribution by Position",
        labels={"position": "Position", "rating": "Rating"},
    )
    fig_box.update_layout(
        **_DARK,
        xaxis=_GRID,
        yaxis=_GRID,
        legend=dict(font=dict(color="#e0e0e0")),
    )

    col_bar, col_box = st.columns(2)
    col_bar.plotly_chart(fig_bar, use_container_width=True)
    col_box.plotly_chart(fig_box, use_container_width=True)

    # ── Position summary table ────────────────────────────────────────────────
    st.subheader("📋 Position Summary")
    pos_summary = (
        df.groupby("position")
        .agg(
            Avg_Goals=("goals", "mean"),
            Avg_Assists=("assists", "mean"),
            Avg_Pass_Accuracy=("pass_accuracy", "mean"),
            Avg_Rating=("rating", "mean"),
            Avg_Dribbles=("dribbles", "mean"),
            Player_Count=("player_id", "nunique"),
        )
        .reset_index()
    )
    pos_summary["Avg_Goals"] = pos_summary["Avg_Goals"].round(1)
    pos_summary["Avg_Assists"] = pos_summary["Avg_Assists"].round(1)
    pos_summary["Avg_Pass_Accuracy"] = pos_summary["Avg_Pass_Accuracy"].round(1)
    pos_summary["Avg_Rating"] = pos_summary["Avg_Rating"].round(2)
    pos_summary["Avg_Dribbles"] = pos_summary["Avg_Dribbles"].round(1)

    # Sort by logical positional order
    _POS_ORDER = {"GK": 0, "DEF": 1, "MID": 2, "FWD": 3}
    pos_summary["_order"] = pos_summary["position"].map(_POS_ORDER)
    pos_summary = pos_summary.sort_values("_order").drop(columns="_order").reset_index(drop=True)
    pos_summary.columns = [
        "Position", "Avg Goals", "Avg Assists", "Avg Pass Accuracy",
        "Avg Rating", "Avg Dribbles", "Player Count",
    ]
    st.dataframe(pos_summary, use_container_width=True)

    show_data_table(df)


def show_data_table(df: pd.DataFrame) -> None:
    st.markdown("---")
    st.subheader("📄 Player Statistics Table")

    # Reorder columns for readability (drop player_id from display only)
    display_cols = [
        "player_name", "team", "position", "season", "age",
        "matches_played", "minutes_played", "goals", "assists",
        "shots", "shots_on_target", "pass_accuracy", "dribbles",
        "yellow_cards", "red_cards", "rating",
    ]
    display_df = df[display_cols]

    st.caption(f"Showing {len(display_df):,} rows × {len(display_df.columns)} columns")
    st.dataframe(display_df, use_container_width=True, height=400)

    # CSV download — full df including player_id
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered Data as CSV",
        data=csv_bytes,
        file_name="football_stats_export.csv",
        mime="text/csv",
    )


# ── Page routing ──────────────────────────────────────────────────────────────
if page == "Overview":
    show_overview(filtered_df)
elif page == "Player Analysis":
    show_player_analysis(filtered_df)
elif page == "Team Analysis":
    show_team_analysis(filtered_df)
elif page == "Position Analysis":
    show_position_analysis(filtered_df)
