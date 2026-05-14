# Homework 7 - Interactive Dashboard

## What this is
Interactive Streamlit dashboard built on `stats.csv` with:
- 6 required interactive plots (plus 1 bonus plot)
- at least 2 advanced multivariate views
- shared real-time filters across all views
- responsive data table tied to the same filters

## Included views
1. Scoring vs efficiency bubble scatter  
2. Rebounds box plot by position  
3. Points-per-game histogram  
4. Top N player-seasons by BPM bar chart  
5. **Advanced** correlation heatmap  
6. **Advanced** parallel-coordinates plot (z-scored)  
7. **Advanced bonus** 3D scatter

## Controls
- Season range
- Position filter
- Team filter
- Minimum games played
- Minimum total minutes
- Top N size for BPM ranking

All charts and the table use the same filtered subset.

## Run locally
From the `homework7_dashboard` folder:

```powershell
pip install -r requirements.txt
streamlit run app.py
```

Then open the local URL shown in terminal (usually `http://localhost:8501`).

## Dataset assumptions
- File `../stats.csv` exists relative to this folder.
- Position hybrids are simplified (`SF-SG -> SF`) for consistent grouping.
- Required numeric columns are cleaned via `dropna` per visual and normalized for parallel coordinates.
