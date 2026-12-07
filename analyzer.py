import pandas as pd
import numpy as np


# Dictionary for standardizing renamed IPL franchises
TEAM_NAME_MAP = {
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Deccan Chargers": "Sunrisers Hyderabad",
}

# Dictionary for standardizing split season labels
SEASON_MAP = {
    "2007/08": "2008",
    "2009/10": "2010",
    "2020/21": "2020",
}


class IPLAnalyzer:
    """Loads, cleans, and analyses IPL match data."""

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.raw_df = None
        self.df = None
        self.load_data()
        self.clean_data()

    def load_data(self):
        """Load the CSV file with exception handling."""
        try:
            self.raw_df = pd.read_csv(self.filepath)
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Dataset not found at '{self.filepath}'. "
                "Please place matches.csv in the correct folder."
            )
        except pd.errors.EmptyDataError:
            raise ValueError("The CSV file is empty.")

    def clean_data(self):
        """Handle missing values and standardize team, venue, and season names."""
        df = self.raw_df.copy()

        # Standardize season values to 4-digit year strings
        if "season" in df.columns:
            df["season"] = df["season"].astype(str).str.strip().replace(SEASON_MAP)

        # Standardize team names across all team-related columns
        team_cols = ("team1", "team2", "toss_winner", "winner")
        for col in team_cols:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip().replace(TEAM_NAME_MAP)
                df.loc[df[col].isin(["nan", "None", ""]), col] = np.nan

        # Standardize venue names (remove trailing city suffix after comma)
        if "venue" in df.columns:
            df["venue"] = (
                df["venue"]
                .fillna("Unknown Venue")
                .astype(str)
                .str.split(",")
                .str[0]
                .str.strip()
            )

        # Fill missing non-critical fields
        if "city" in df.columns:
            df["city"] = df["city"].fillna("Unknown")
        if "player_of_match" in df.columns:
            df["player_of_match"] = df["player_of_match"].fillna("No Award")

        self.df = df

    def get_dataset_overview(self) -> dict:
        """Return rows, columns, data types, missing values, and seasons covered."""
        seasons = sorted(self.df["season"].dropna().unique().tolist())
        return {
            "rows": self.raw_df.shape[0],
            "columns": self.raw_df.shape[1],
            "column_names": list(self.raw_df.columns),
            "dtypes": self.raw_df.dtypes.to_dict(),
            "missing_values": self.raw_df.isnull().sum().to_dict(),
            "seasons": seasons,
        }

    def _decided_matches(self) -> pd.DataFrame:
        """Return only matches that have a valid winner."""
        return self.df.dropna(subset=["winner"])

    def get_all_teams(self) -> list:
        """Return a sorted list of all unique teams."""
        teams = set(self.df["team1"].dropna()).union(set(self.df["team2"].dropna()))
        return sorted(teams)

    def get_team_performance(self) -> pd.DataFrame:
        """Calculate matches played, won, and win % for each team (excluding no-result)."""
        decided = self._decided_matches()
        teams = self.get_all_teams()
        records = []

        for team in teams:
            played = int(((decided["team1"] == team) | (decided["team2"] == team)).sum())
            won = int((decided["winner"] == team).sum())
            win_pct = np.round((won / played) * 100, 2) if played > 0 else 0.0
            records.append((team, played, won, win_pct))

        result_df = pd.DataFrame(records, columns=["Team", "Played", "Won", "Win %"])
        return result_df.sort_values(by="Win %", ascending=False).reset_index(drop=True)

    def get_toss_analysis(self) -> dict:
        """Calculate how often the toss winner also wins the match."""
        decided = self._decided_matches()
        total = len(decided)
        toss_won_match = int((decided["toss_winner"] == decided["winner"]).sum())
        toss_lost_match = total - toss_won_match
        win_pct = float(np.round((toss_won_match / total) * 100, 2)) if total > 0 else 0.0

        return {
            "total_decided": total,
            "toss_winner_won": toss_won_match,
            "toss_winner_lost": toss_lost_match,
            "win_percentage": win_pct,
        }

    def get_venue_analysis(self, venue_query: str) -> dict | None:
        """Compare batting-first vs fielding-first wins at a specific venue."""
        decided = self._decided_matches()
        # Case-insensitive match
        mask = decided["venue"].str.lower() == venue_query.strip().lower()
        venue_df = decided[mask]

        if venue_df.empty:
            return None

        total = len(venue_df)

        # Determine if winner batted first or fielded first
        # Works with both newer ('result' == 'runs'/'wickets') and older ('win_by_runs') schemas
        if "result" in venue_df.columns and venue_df["result"].isin(["runs", "wickets"]).any():
            won_bat_first = int((venue_df["result"] == "runs").sum())
            won_field_first = int((venue_df["result"] == "wickets").sum())
        elif "win_by_runs" in venue_df.columns:
            won_bat_first = int((venue_df["win_by_runs"] > 0).sum())
            won_field_first = int((venue_df["win_by_wickets"] > 0).sum())
        else:
            # Fallback using toss_decision
            bat_first_win = (
                ((venue_df["toss_decision"] == "bat") & (venue_df["toss_winner"] == venue_df["winner"]))
                | ((venue_df["toss_decision"] == "field") & (venue_df["toss_winner"] != venue_df["winner"]))
            )
            won_bat_first = int(bat_first_win.sum())
            won_field_first = total - won_bat_first

        bat_pct = float(np.round((won_bat_first / total) * 100, 2)) if total > 0 else 0.0
        field_pct = float(np.round((won_field_first / total) * 100, 2)) if total > 0 else 0.0

        return {
            "venue": venue_df["venue"].iloc[0],
            "total_decided": total,
            "won_bat_first": won_bat_first,
            "bat_first_pct": bat_pct,
            "won_field_first": won_field_first,
            "field_first_pct": field_pct,
        }

    def get_top_players(self, top_n: int = 10) -> pd.DataFrame:
        """Return the top N Player of the Match award winners."""
        valid_players = self.df[self.df["player_of_match"] != "No Award"]
        counts = valid_players["player_of_match"].value_counts().head(top_n)
        return counts.reset_index().rename(
            columns={"player_of_match": "Player", "count": "Awards", "index": "Player"}
        )

    def get_head_to_head(self, team1: str, team2: str) -> dict:
        """Calculate head-to-head record between two teams."""
        mask = (
            ((self.df["team1"] == team1) & (self.df["team2"] == team2))
            | ((self.df["team1"] == team2) & (self.df["team2"] == team1))
        )
        h2h_df = self.df[mask]
        played = len(h2h_df)
        team1_won = int((h2h_df["winner"] == team1).sum())
        team2_won = int((h2h_df["winner"] == team2).sum())
        no_result = played - (team1_won + team2_won)

        return {
            "team1": team1,
            "team2": team2,
            "played": played,
            "team1_won": team1_won,
            "team2_won": team2_won,
            "no_result": no_result,
        }

    def get_matches_per_season(self) -> pd.Series:
        """Return total matches played in each season, sorted chronologically."""
        return self.df.groupby("season").size().sort_index()

    def save_report(self, filename: str):
        """Save a formatted summary report to a text or CSV file."""
        team_perf = self.get_team_performance()
        toss = self.get_toss_analysis()
        top_players = self.get_top_players(10)

        if filename.lower().endswith(".csv"):
            team_perf.to_csv(filename, index=False)
            return

        with open(filename, "w", encoding="utf-8") as f:
            f.write("===== IPL MATCH ANALYZER REPORT =====\n\n")
            f.write("--- Toss Analysis ---\n")
            f.write(f"Matches with a winner      : {toss['total_decided']}\n")
            f.write(f"Toss winner won the match  : {toss['toss_winner_won']}\n")
            f.write(f"Toss winner lost the match : {toss['toss_winner_lost']}\n")
            f.write(f"Toss winner win percentage : {toss['win_percentage']:.2f}%\n\n")

            f.write("--- Team Performance ---\n")
            f.write(team_perf.to_string(index=False))
            f.write("\n\n--- Top 10 Player of the Match Winners ---\n")
            f.write(top_players.to_string(index=False))
            f.write("\n")
