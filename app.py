import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="NBA Player-Season Dashboard",
    page_icon="🏀",
    layout="wide",
)


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["pos_simple"] = df["pos"].astype(str).str.split("-").str[0]
    numeric_cols = [
        "season",
        "age",
        "g",
        "mp",
        "pts_per_g",
        "ast_per_g",
        "trb_per_g",
        "stl_per_g",
        "blk_per_g",
        "ts_pct",
        "usg_pct",
        "bpm",
        "vorp",
        "ws",
        "award_share",
        "win_loss_pct",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def zscore_frame(frame: pd.DataFrame) -> pd.DataFrame:
    means = frame.mean(axis=0)
    stds = frame.std(axis=0, ddof=0).replace(0, 1.0)
    return (frame - means) / stds


def apply_global_style() -> None:
    st.markdown(
        """
        <style>
        .main {
            background: linear-gradient(180deg, #f5f7fa 0%, #eef3f8 100%);
        }
        .block-container {
            padding-top: 1.3rem;
            padding-bottom: 1.6rem;
        }
        h1, h2, h3 {
            letter-spacing: 0.2px;
        }
        div[data-testid="stMetricValue"] {
            color: #0b3d91;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    apply_global_style()
    df = load_data("../stats.csv")

    st.title("🏀 NBA Player-Season Interactive Dashboard")
    st.markdown(
        """
        **Dataset summary**  
        Source: local coursework dataset (`stats.csv`) with NBA player-season statistics.  
        Contains player identity, team, position, per-game stats, advanced metrics, and context variables across seasons.

        **Dashboard goal**  
        Explore scoring, efficiency, role, impact, and position patterns with linked filters and interactive views.
        """
    )

    # ------------------------
    # Global controls
    # ------------------------
    st.sidebar.header("Global Filters")

    min_season = int(df["season"].min())
    max_season = int(df["season"].max())
    season_range = st.sidebar.slider(
        "Season Range",
        min_value=min_season,
        max_value=max_season,
        value=(min_season, max_season),
        step=1,
    )

    all_positions = ["PG", "SG", "SF", "PF", "C"]
    selected_pos = st.sidebar.multiselect(
        "Positions",
        options=all_positions,
        default=all_positions,
    )

    teams_sorted = sorted(df["team_id"].dropna().unique().tolist())
    selected_teams = st.sidebar.multiselect(
        "Teams (optional)",
        options=teams_sorted,
        default=[],
        help="Leave empty to include all teams.",
    )

    min_games = st.sidebar.slider("Minimum games played", min_value=0, max_value=82, value=20, step=1)
    min_minutes = st.sidebar.slider("Minimum total minutes", min_value=0, max_value=3500, value=500, step=50)
    top_n = st.sidebar.slider("Top N players (bar chart)", min_value=5, max_value=30, value=12, step=1)

    # ------------------------
    # Shared filtering
    # ------------------------
    filtered = df.copy()
    filtered = filtered[
        (filtered["season"] >= season_range[0])
        & (filtered["season"] <= season_range[1])
        & (filtered["g"] >= min_games)
        & (filtered["mp"] >= min_minutes)
        & (filtered["pos_simple"].isin(selected_pos))
    ]
    if selected_teams:
        filtered = filtered[filtered["team_id"].isin(selected_teams)]

    # Required columns for most visuals
    required_cols = [
        "player",
        "season",
        "team_id",
        "pos_simple",
        "pts_per_g",
        "ast_per_g",
        "trb_per_g",
        "stl_per_g",
        "blk_per_g",
        "ts_pct",
        "usg_pct",
        "bpm",
        "vorp",
        "ws",
        "award_share",
        "win_loss_pct",
    ]
    filtered = filtered.dropna(subset=[c for c in required_cols if c in filtered.columns]).copy()
    filtered["season_player"] = filtered["season"].astype(int).astype(str) + " " + filtered["player"].astype(str)

    st.subheader("Filtered Snapshot")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows", f"{len(filtered):,}")
    c2.metric("Seasons", f"{filtered['season'].nunique():,}")
    c3.metric("Players", f"{filtered['player'].nunique():,}")
    c4.metric("Teams", f"{filtered['team_id'].nunique():,}")

    if filtered.empty:
        st.warning("No rows match current filters. Relax filters and try again.")
        return

    # ------------------------
    # Plot 1: Scatter (interactive)
    # ------------------------
    st.markdown("### 1) Scoring Volume vs Efficiency")
    fig_scatter = px.scatter(
        filtered,
        x="pts_per_g",
        y="ts_pct",
        color="pos_simple",
        size="usg_pct",
        hover_data=["player", "season", "team_id", "bpm", "ws"],
        title="Points per Game vs True Shooting % (bubble size = Usage %)",
        color_discrete_map={"PG": "#0057ff", "SG": "#ff2d2d", "SF": "#00a651", "PF": "#ff8c00", "C": "#8a2be2"},
        height=480,
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

    # ------------------------
    # Plot 2: Box plot by position
    # ------------------------
    st.markdown("### 2) Rebounds Distribution by Position")
    fig_box = px.box(
        filtered,
        x="pos_simple",
        y="trb_per_g",
        color="pos_simple",
        title="Rebounds per Game by Position",
        color_discrete_map={"PG": "#0057ff", "SG": "#ff2d2d", "SF": "#00a651", "PF": "#ff8c00", "C": "#8a2be2"},
        category_orders={"pos_simple": ["PG", "SG", "SF", "PF", "C"]},
        height=430,
    )
    st.plotly_chart(fig_box, use_container_width=True)

    # ------------------------
    # Plot 3: Histogram
    # ------------------------
    st.markdown("### 3) Scoring Distribution")
    fig_hist = px.histogram(
        filtered,
        x="pts_per_g",
        nbins=30,
        color="pos_simple",
        barmode="overlay",
        opacity=0.55,
        title="Distribution of Points per Game",
        color_discrete_map={"PG": "#0057ff", "SG": "#ff2d2d", "SF": "#00a651", "PF": "#ff8c00", "C": "#8a2be2"},
        height=430,
    )
    st.plotly_chart(fig_hist, use_container_width=True)

    # ------------------------
    # Plot 4: Top N BPM bar
    # ------------------------
    st.markdown("### 4) Top Player-Seasons by BPM")
    top_bpm = filtered.nlargest(top_n, "bpm").sort_values("bpm", ascending=True)
    fig_bar = px.bar(
        top_bpm,
        x="bpm",
        y="season_player",
        color="pos_simple",
        orientation="h",
        title=f"Top {top_n} Player-Seasons by BPM",
        hover_data=["team_id", "ws", "vorp", "pts_per_g"],
        color_discrete_map={"PG": "#0057ff", "SG": "#ff2d2d", "SF": "#00a651", "PF": "#ff8c00", "C": "#8a2be2"},
        height=500,
    )
    st.plotly_chart(fig_bar, use_container_width=True)

    # ------------------------
    # Plot 5 (Advanced): Correlation heatmap
    # ------------------------
    st.markdown("### 5) Advanced View: Correlation Heatmap")
    heat_cols = ["pts_per_g", "ast_per_g", "trb_per_g", "stl_per_g", "blk_per_g", "ts_pct", "usg_pct", "bpm", "ws", "vorp"]
    corr = filtered[heat_cols].corr(numeric_only=True)
    fig_heat = px.imshow(
        corr,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Correlation Matrix of Key Metrics",
        height=560,
    )
    st.plotly_chart(fig_heat, use_container_width=True)

    # ------------------------
    # Plot 6 (Advanced): Parallel Coordinates
    # ------------------------
    st.markdown("### 6) Advanced View: Parallel Coordinates (Standardized)")
    par_cols = ["pts_per_g", "ast_per_g", "trb_per_g", "ts_pct", "usg_pct", "bpm"]
    par_frame = filtered[par_cols + ["pos_simple"]].copy()
    par_frame[par_cols] = zscore_frame(par_frame[par_cols])
    pos_to_num = {"PG": 0, "SG": 1, "SF": 2, "PF": 3, "C": 4}
    par_frame["pos_code"] = par_frame["pos_simple"].map(pos_to_num)

    fig_par = px.parallel_coordinates(
        par_frame,
        dimensions=par_cols,
        color="pos_code",
        color_continuous_scale=[
            [0.00, "#0057ff"],  # PG
            [0.25, "#ff2d2d"],  # SG
            [0.50, "#00a651"],  # SF
            [0.75, "#ff8c00"],  # PF
            [1.00, "#8a2be2"],  # C
        ],
        labels={c: c for c in par_cols},
        title="Standardized Multivariate Player Profiles",
    )
    fig_par.update_layout(height=520, coloraxis_showscale=False)
    st.plotly_chart(fig_par, use_container_width=True)

    # ------------------------
    # Plot 7 (Advanced bonus): 3D scatter
    # ------------------------
    st.markdown("### 7) Advanced Bonus: 3D Skill-Role-Impact Space")
    fig_3d = px.scatter_3d(
        filtered,
        x="pts_per_g",
        y="ast_per_g",
        z="bpm",
        color="pos_simple",
        size="usg_pct",
        hover_data=["player", "season", "team_id", "ts_pct", "ws"],
        title="3D View: Scoring, Playmaking, and Impact",
        color_discrete_map={"PG": "#0057ff", "SG": "#ff2d2d", "SF": "#00a651", "PF": "#ff8c00", "C": "#8a2be2"},
        height=620,
    )
    st.plotly_chart(fig_3d, use_container_width=True)

    # ------------------------
    # Interactive data table
    # ------------------------
    st.markdown("### Data Table (Responds to Same Filters)")
    table_cols = [
        "season",
        "player",
        "team_id",
        "pos_simple",
        "g",
        "mp",
        "pts_per_g",
        "ast_per_g",
        "trb_per_g",
        "ts_pct",
        "usg_pct",
        "bpm",
        "ws",
        "vorp",
        "award_share",
    ]
    st.dataframe(
        filtered[table_cols].sort_values(["season", "bpm"], ascending=[True, False]),
        use_container_width=True,
        height=420,
    )

    st.markdown(
        """
        ---
        **Notes for presentation**  
        - All plots and the table use the same filtered subset (season, position, team, games, minutes).  
        - Data are cleaned (`dropna` on required columns) and normalized where needed (parallel-coordinates z-scores).  
        - Advanced multivariate visuals included: correlation heatmap, parallel coordinates, and 3D scatter.
        """
    )


if __name__ == "__main__":
    main()
