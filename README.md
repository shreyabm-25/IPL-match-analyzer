# IPL-match-analyzer
Menu-driven Python application using Pandas, NumPy, and Matplotlib to analyse IPL match data (2008–2024), toss impact, team/venue stats, and top players.
# IPL Match Analyzer

A menu-driven Python application that analyses historical Indian Premier League (IPL) match data to determine whether winning the toss helps a team win the match, alongside team, venue, and player performance.

## Dataset
- **Source:** IPL Complete Dataset (Kaggle) — `matches.csv`
- **Seasons Covered:** 2008 to 2024
- **Key Columns Used:** `season`, `city`, `venue`, `team1`, `team2`, `toss_winner`, `toss_decision`, `winner`, `result`, `player_of_match`

## Features
- Dataset overview (rows, columns, data types, missing values)
- Automated data cleaning and franchise/venue/season standardization
- Team performance summary (matches played, won, win %)
- Toss impact analysis (decided matches only)
- Venue-wise batting first vs. fielding first comparison
- Top 10 Player of the Match award winners
- Head-to-head team comparison
- Matplotlib visualizations (team wins bar chart, toss impact pie chart, matches per season line chart)
- Exportable summary report (`.txt` / `.csv`)

## How to Run
```bash
pip install -r requirements.txt
python main.py
