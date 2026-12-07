import sys
from analyzer import IPLAnalyzer
import visualizer


MENU_OPTIONS = (
    "1. Dataset overview",
    "2. Team performance",
    "3. Toss analysis",
    "4. Venue analysis",
    "5. Top Player of the Match winners",
    "6. Head-to-head record",
    "7. Show charts",
    "8. Save report",
    "0. Exit",
)


def print_menu():
    print("\n===== IPL MATCH ANALYZER =====")
    for option in MENU_OPTIONS:
        print(option)


def get_valid_team(prompt: str, valid_teams: list) -> str:
    """Prompt until the user enters a valid team name (case-insensitive)."""
    lookup = {t.lower(): t for t in valid_teams}
    while True:
        name = input(prompt).strip()
        if name.lower() in lookup:
            return lookup[name.lower()]
        print("Team not found. Please try again.")


def main():
    filepath = "data/matches.csv"
    try:
        analyzer = IPLAnalyzer(filepath)
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}")
        sys.exit(1)

    valid_teams = analyzer.get_all_teams()

    while True:
        print_menu()
        try:
            choice = int(input("Enter your choice: ").strip())
            if choice < 0 or choice > 8:
                raise ValueError
        except ValueError:
            print("Invalid input. Please enter a number from 0 to 8.")
            continue

        if choice == 0:
            print("Thank you for using IPL Match Analyzer.")
            break

        elif choice == 1:
            info = analyzer.get_dataset_overview()
            print(f"\nRows: {info['rows']} | Columns: {info['columns']}")
            print(f"Seasons covered: {info['seasons'][0]} to {info['seasons'][-1]}")
            print("\nColumn Data Types & Missing Values:")
            for col in info["column_names"]:
                print(f"  {col:<22} | Type: {str(info['dtypes'][col]):<10} | Missing: {info['missing_values'][col]}")

        elif choice == 2:
            df = analyzer.get_team_performance()
            print(f"\n{'Team':<32} {'Played':>8} {'Won':>8} {'Win %':>8}")
            print("-" * 60)
            for _, row in df.iterrows():
                print(f"{row['Team']:<32} {int(row['Played']):>8} {int(row['Won']):>8} {row['Win %']:>8.2f}")

        elif choice == 3:
            toss = analyzer.get_toss_analysis()
            print(f"\nMatches with a winner      : {toss['total_decided']}")
            print(f"Toss winner won the match  : {toss['toss_winner_won']}")
            print(f"Toss winner lost the match : {toss['toss_winner_lost']}")
            print(f"Toss winner win percentage : {toss['win_percentage']:.2f}%")

        elif choice == 4:
            venue_name = input("Enter venue name: ").strip()
            result = analyzer.get_venue_analysis(venue_name)
            if result is None:
                print("Venue not found. Sample venues:")
                for v in sorted(analyzer.df["venue"].unique())[:10]:
                    print(f"  - {v}")
            else:
                print(f"\nVenue                      : {result['venue']}")
                print(f"Matches with a winner      : {result['total_decided']}")
                print(f"Won batting first          : {result['won_bat_first']} ({result['bat_first_pct']:.2f}%)")
                print(f"Won fielding first         : {result['won_field_first']} ({result['field_first_pct']:.2f}%)")

        elif choice == 5:
            top_players = analyzer.get_top_players(10)
            print(f"\n{'Player':<28} {'Awards':>8}")
            print("-" * 38)
            for _, row in top_players.iterrows():
                print(f"{row['Player']:<28} {int(row['Awards']):>8}")

        elif choice == 6:
            team1 = get_valid_team("Enter first team: ", valid_teams)
            team2 = get_valid_team("Enter second team: ", valid_teams)
            h2h = analyzer.get_head_to_head(team1, team2)
            print(f"\nMatches played : {h2h['played']}")
            print(f"{h2h['team1']} won : {h2h['team1_won']}")
            print(f"{h2h['team2']} won : {h2h['team2_won']}")
            print(f"No result      : {h2h['no_result']}")

        elif choice == 7:
            print("\nGenerating charts... (Close each chart window to view the next)")
            visualizer.plot_wins_by_team(analyzer.get_team_performance())
            visualizer.plot_toss_impact(analyzer.get_toss_analysis())
            visualizer.plot_matches_per_season(analyzer.get_matches_per_season())

        elif choice == 8:
            filename = input("Enter file name (e.g., summary.txt or summary.csv): ").strip()
            if not filename:
                print("Invalid file name.")
                continue
            try:
                analyzer.save_report(filename)
                print(f"Report saved to {filename}")
            except OSError as e:
                print(f"Could not save file: {e}")


if __name__ == "__main__":
    main()
