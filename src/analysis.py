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


def calc_points_by_season(rows):
    grouped = {}
    for row in rows:
        season = row["season"]
        grouped.setdefault(season, []).append(row["points"])
    result = []
    for season in sorted(grouped):
        season_points = grouped[season]
        result.append(
            {
                "season": season,
                "teams": len(season_points),
                "total_points": sum(season_points),
                "avg_points": sum(season_points) / len(season_points),
            }
        )
    return result


def compare_divisions(rows):
    grouped = {}
    for row in rows:
        division = row["division"]
        grouped.setdefault(division, []).append(row)
    comparison = {}
    for division, items in sorted(grouped.items()):
        total_points = sum(item["points"] for item in items)
        total_played = sum(item["played"] for item in items)
        total_goals = sum(item["goals_for"] for item in items)
        comparison[division] = {
            "rows": len(items),
            "total_points": total_points,
            "avg_points": total_points / len(items),
            "avg_played": total_played / len(items),
            "avg_goals": total_goals / len(items),
            "points_per_match": total_points / total_played,
        }
    return comparison


def calc_points_per_match(rows):
    per_row = []
    team_points = {}
    team_played = {}
    for row in rows:
        ppm = row["points"] / row["played"]
        per_row.append(
            {
                "season": row["season"],
                "division": row["division"],
                "team_name": row["team_name"],
                "points": row["points"],
                "played": row["played"],
                "points_per_match": ppm,
            }
        )
        team = row["team_name"]
        team_points[team] = team_points.get(team, 0) + row["points"]
        team_played[team] = team_played.get(team, 0) + row["played"]

    avg_ppm = sum(item["points_per_match"] for item in per_row) / len(per_row)
    best_row = max(per_row, key=lambda item: item["points_per_match"])
    worst_row = min(per_row, key=lambda item: item["points_per_match"])

    team_avg_ppm = {
        team: team_points[team] / team_played[team] for team in team_points
    }
    best_team = max(team_avg_ppm.items(), key=lambda item: item[1])

    return {
        "rows": per_row,
        "average": avg_ppm,
        "best_row": best_row,
        "worst_row": worst_row,
        "best_team": best_team,
    }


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
    by_season = calc_points_by_season(rows)
    peak = max(by_season, key=lambda item: item["total_points"])
    print(f"Пиковый сезон: {peak['season']} ({peak['total_points']} очков, среднее {peak['avg_points']:.2f})")
    divisions = compare_divisions(rows)
    for name, stats in divisions.items():
        print(f"{name}: строк={stats['rows']}, среднее очков={stats['avg_points']:.2f}, очки/матч={stats['points_per_match']:.3f}")
    ppm_stats = calc_points_per_match(rows)
    best_ppm = ppm_stats["best_row"]
    print(
        f"Очки/матчи: среднее={ppm_stats['average']:.3f}, лучший сезон={best_ppm['team_name']} "
        f"({best_ppm['season']}, {best_ppm['points']}/{best_ppm['played']}={best_ppm['points_per_match']:.3f})"
    )


if __name__ == "__main__":
    main()
