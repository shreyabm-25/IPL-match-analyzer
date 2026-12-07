import matplotlib.pyplot as plt


def plot_wins_by_team(team_perf_df):
    """Bar chart: Wins by each team."""
    sorted_df = team_perf_df.sort_values(by="Won", ascending=True)
    plt.figure(figsize=(10, 6))
    plt.barh(sorted_df["Team"], sorted_df["Won"], color="#2b6cb0")
    plt.title("Total IPL Wins by Each Team")
    plt.xlabel("Matches Won")
    plt.ylabel("Team")
    plt.tight_layout()
    plt.show()


def plot_toss_impact(toss_stats: dict):
    """Pie chart: Whether the toss winner won or lost the match."""
    labels = ["Toss Winner Won", "Toss Winner Lost"]
    sizes = [toss_stats["toss_winner_won"], toss_stats["toss_winner_lost"]]
    colors = ["#38a169", "#e53e3e"]

    plt.figure(figsize=(6, 6))
    plt.pie(
        sizes,
        labels=labels,
        colors=colors,
        autopct="%1.2f%%",
        startangle=90,
        explode=(0.04, 0),
    )
    plt.title("Impact of Winning the Toss on Match Outcome")
    plt.tight_layout()
    plt.show()


def plot_matches_per_season(season_counts):
    """Line chart: Matches played in each season."""
    plt.figure(figsize=(10, 5))
    plt.plot(
        season_counts.index,
        season_counts.values,
        marker="o",
        linestyle="-",
        color="#d69e2e",
        linewidth=2,
    )
    plt.title("IPL Matches Played Per Season")
    plt.xlabel("Season")
    plt.ylabel("Number of Matches")
    plt.xticks(rotation=45)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.show()
