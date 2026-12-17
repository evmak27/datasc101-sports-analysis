from pathlib import Path
from load_data import load_standings


BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_PATH = BASE_DIR / "results" / "answers.txt"
CHARTS_DIR = BASE_DIR / "charts"


def count_rows(rows):
    return len(rows)


def calc_points_summary(rows):
    total_points = sum(row["points"] for row in rows)
    avg_points = total_points / len(rows)
    min_points = min(row["points"] for row in rows)
    max_points = max(row["points"] for row in rows)
    return {
        "total": total_points,
        "average": avg_points,
        "min": min_points,
        "max": max_points,
    }


def calc_team_totals(rows):
    totals = {}
    seasons_count = {}
    for row in rows:
        team = row["team_name"]
        totals[team] = totals.get(team, 0) + row["points"]
        seasons_count[team] = seasons_count.get(team, 0) + 1
    ranked = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    return ranked, seasons_count


def find_best_single_season(rows):
    return max(rows, key=lambda row: row["points"])


def main():
    rows = load_standings()
    print(f"Количество строк: {count_rows(rows)}")
    summary = calc_points_summary(rows)
    print(f"Сумма очков: {summary['total']}, среднее: {summary['average']:.2f}")
    ranked_teams, seasons_count = calc_team_totals(rows)
    top_team, top_points = ranked_teams[0]
    print(f"Лидер по сумме очков: {top_team} ({top_points} за {seasons_count[top_team]} сезонов)")
    best = find_best_single_season(rows)
    print(f"Рекорд за один сезон: {best['team_name']} ({best['season']}, {best['division']}) — {best['points']} очков")


if __name__ == "__main__":
    main()
