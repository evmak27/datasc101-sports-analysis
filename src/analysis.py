from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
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


def run_numpy_analysis(rows):
    values = np.array([row["points"] for row in rows], dtype=float)
    goals = np.array([row["goals_for"] for row in rows], dtype=float)
    above_average = values[values > values.mean()]
    table = np.array([[row["played"], row["points"]] for row in rows], dtype=int)
    table_slice = table[:3, :2]
    correlation = float(np.corrcoef(goals, values)[0, 1])
    return {
        "values_shape": values.shape,
        "values_mean": float(values.mean()),
        "values_median": float(np.median(values)),
        "values_max": float(values.max()),
        "above_average_count": int(len(above_average)),
        "table_shape": table.shape,
        "table_slice": table_slice,
        "goals_points_corr": correlation,
    }


def format_numpy_section(numpy_stats):
    lines = [
        "",
        "7. Блок NumPy",
        f"Одномерный массив values (points): shape = {numpy_stats['values_shape']}",
        f"values.mean() = {numpy_stats['values_mean']:.2f}",
        f"np.median(values) = {numpy_stats['values_median']:.2f}",
        f"values.max() = {numpy_stats['values_max']:.0f}",
        f"Булева маска above_average = values[values > values.mean()]: len(above_average) = {numpy_stats['above_average_count']}",
        f"Двумерный массив table ([played, points]): shape = {numpy_stats['table_shape']}",
        "Срез table[:3, :2]:",
        str(numpy_stats["table_slice"]),
        f"Корреляция забитых голов и очков (np.corrcoef): r = {numpy_stats['goals_points_corr']:.3f}",
    ]
    return "\n".join(lines)


def format_report(rows, summary, ranked_teams, seasons_count, best_season, by_season, divisions, ppm_stats, numpy_stats):
    top_team, top_points = ranked_teams[0]
    peak_season = max(by_season, key=lambda item: item["total_points"])
    low_season = min(by_season, key=lambda item: item["total_points"])
    best_ppm = ppm_stats["best_row"]
    worst_ppm = ppm_stats["worst_row"]
    best_team_ppm, best_team_ppm_val = ppm_stats["best_team"]

    lines = [
        "============================================================",
        "ОТЧЕТ ПО АНАЛИЗУ ДАННЫХ: АНГЛИЙСКИЙ ФУТБОЛ (2004-2023)",
        "Исследовательский вопрос: Какие команды и сезоны набирают больше очков?",
        "============================================================",
        "",
        "1. Объем данных",
        f"Количество прочитанных строк из CSV: {count_rows(rows)}",
        f"Количество уникальных команд: {len(ranked_teams)}",
        f"Диапазон сезонов: {by_season[0]['season']}-{by_season[-1]['season']} ({len(by_season)} сезонов)",
        "",
        "2. Сводка по столбцу points (набранные очки)",
        f"Сумма очков: {summary['total']}",
        f"Среднее количество очков за сезон: {summary['average']:.2f}",
        f"Минимум очков за сезон: {summary['min']}",
        f"Максимум очков за сезон: {summary['max']}",
        "",
        "3. Лидеры среди команд",
        f"Лидер по сумме очков за все сезоны: {top_team} - {top_points} очков (сезонов: {seasons_count[top_team]})",
        f"Рекорд по очкам за один сезон: {best_season['team_name']} ({best_season['season']}, {best_season['division']}) - {best_season['points']} очков в {best_season['played']} матчах",
        "Топ-10 команд по сумме очков:",
    ]

    for idx, (team, pts) in enumerate(ranked_teams[:10], start=1):
        lines.append(f"  {idx:2d}. {team}: {pts} очков (сезонов: {seasons_count[team]})")

    lines.extend(
        [
            "",
            "4. Очки по сезонам в хронологическом порядке",
            f"Пиковый сезон: {peak_season['season']} - {peak_season['total_points']} очков (в среднем {peak_season['avg_points']:.2f} на команду)",
            f"Самый низкорезультативный сезон: {low_season['season']} - {low_season['total_points']} очков (в среднем {low_season['avg_points']:.2f} на команду)",
        ]
    )

    for item in by_season:
        lines.append(
            f"  Сезон {item['season']}: команд={item['teams']}, сумма очков={item['total_points']}, среднее={item['avg_points']:.2f}"
        )

    lines.extend(["", "5. Сравнение двух групп (дивизионы)"])
    for name, stats in divisions.items():
        lines.append(
            f"  {name}: строк={stats['rows']}, сумма очков={stats['total_points']}, "
            f"среднее очков={stats['avg_points']:.2f}, матчей/сезон={stats['avg_played']:.0f}, "
            f"среднее очки/матчи={stats['points_per_match']:.3f}, среднее голов={stats['avg_goals']:.2f}"
        )

    diff_points = divisions["Championship"]["avg_points"] - divisions["Premier League"]["avg_points"]
    diff_ppm = divisions["Premier League"]["points_per_match"] - divisions["Championship"]["points_per_match"]
    lines.append(
        f"  Разница: в Championship в среднем на {diff_points:.2f} очка за сезон больше из-за 46 матчей против 38, "
        f"но в пересчете на матч Premier League выше на {diff_ppm:.3f} очка/матч."
    )

    lines.extend(
        [
            "",
            "6. Вычисляемая метрика: очки / матчи (points_per_match)",
            f"Среднее значение по всему датасету: {ppm_stats['average']:.3f} очка/матч",
            f"Лучший результат за сезон: {best_ppm['team_name']} ({best_ppm['season']}, {best_ppm['division']}) - "
            f"{best_ppm['points']}/{best_ppm['played']} = {best_ppm['points_per_match']:.3f} очка/матч",
            f"Худший результат за сезон: {worst_ppm['team_name']} ({worst_ppm['season']}, {worst_ppm['division']}) - "
            f"{worst_ppm['points']}/{worst_ppm['played']} = {worst_ppm['points_per_match']:.3f} очка/матч",
            f"Лучший средний показатель за все сезоны: {best_team_ppm} - {best_team_ppm_val:.3f} очка/матч",
        ]
    )

    lines.append(format_numpy_section(numpy_stats))
    return "\n".join(lines) + "\n"


def save_report(text, path=RESULTS_PATH):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def plot_by_season(by_season, output_dir=CHARTS_DIR):
    output_dir.mkdir(parents=True, exist_ok=True)
    seasons = [item["season"] for item in by_season]
    avg_points = [item["avg_points"] for item in by_season]
    min_y = min(avg_points) - 0.6
    max_y = max(avg_points) + 0.6

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(seasons, avg_points, marker="o", linewidth=2.2, color="#1f77b4", markersize=6, label="Среднее очков на команду")
    ax.fill_between(seasons, avg_points, min_y, color="#1f77b4", alpha=0.14)

    peak = max(by_season, key=lambda item: item["avg_points"])
    ax.annotate(
        f"Пик: {peak['season']} ({peak['avg_points']:.2f})",
        xy=(peak["season"], peak["avg_points"]),
        xytext=(peak["season"] - 3.2, peak["avg_points"] + 0.32),
        arrowprops={"arrowstyle": "->", "color": "#d62728", "lw": 1.3},
        fontsize=9.5,
        fontweight="bold",
        color="#d62728",
    )

    ax.set_title("Динамика среднего количества очков за сезон (2004-2023)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Сезон (год начала)", fontsize=11)
    ax.set_ylabel("Среднее количество очков, шт.", fontsize=11)
    ax.set_xticks(seasons)
    ax.set_xticklabels([str(year) for year in seasons], rotation=45, ha="right")
    ax.set_ylim(min_y, max_y)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right")

    fig.savefig(output_dir / "by_season.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_by_team(ranked_teams, output_dir=CHARTS_DIR):
    output_dir.mkdir(parents=True, exist_ok=True)
    top_ten = ranked_teams[:10]
    teams = [item[0] for item in top_ten]
    points = [item[1] for item in top_ten]

    fig, ax = plt.subplots(figsize=(11, 6))
    colors = ["#0b559f" if idx < 5 else "#4e8cc2" for idx in range(len(teams))]
    bars = ax.bar(teams, points, color=colors, width=0.65, edgecolor="#1c355e", linewidth=0.7)

    ax.set_ylim(bottom=0, top=max(points) * 1.14)
    for bar, value in zip(bars, points):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + max(points) * 0.015,
            f"{value}",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#1a1a1a",
        )

    ax.set_title("Топ-10 команд по сумме набранных очков (2004-2023)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Команда", fontsize=11)
    ax.set_ylabel("Суммарные очки, шт.", fontsize=11)
    ax.set_xticks(range(len(teams)))
    ax.set_xticklabels(teams, rotation=32, ha="right", fontsize=9.5)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.savefig(output_dir / "by_team.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_distribution(rows, output_dir=CHARTS_DIR):
    output_dir.mkdir(parents=True, exist_ok=True)
    points = np.array([row["points"] for row in rows], dtype=float)
    mean_val = float(points.mean())
    median_val = float(np.median(points))

    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.hist(points, bins=20, color="#3b82f6", alpha=0.75, edgecolor="#1e3a8a", linewidth=0.8)
    ax.axvline(
        mean_val,
        color="#dc2626",
        linestyle="--",
        linewidth=2,
        label=f"Среднее: {mean_val:.2f} очка",
    )
    ax.axvline(
        median_val,
        color="#16a34a",
        linestyle="-.",
        linewidth=2,
        label=f"Медиана: {median_val:.2f} очка",
    )

    ax.set_title("Распределение набранных очков команд за сезон (2004-2023)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Набранные очки за сезон, шт.", fontsize=11)
    ax.set_ylabel("Количество команд-сезонов, шт.", fontsize=11)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper right", frameon=True)

    fig.savefig(output_dir / "distribution.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_scatter(rows, output_dir=CHARTS_DIR):
    output_dir.mkdir(parents=True, exist_ok=True)
    styles = {
        "Premier League": {"color": "#2563eb", "label": "Premier League (38 матчей)"},
        "Championship": {"color": "#ea580c", "label": "Championship (46 матчей)"},
    }

    fig, ax = plt.subplots(figsize=(10, 6))
    for division, style in styles.items():
        subset = [row for row in rows if row["division"] == division]
        x_vals = [row["goals_for"] for row in subset]
        y_vals = [row["points"] for row in subset]
        ax.scatter(
            x_vals,
            y_vals,
            alpha=0.58,
            s=36,
            color=style["color"],
            edgecolors="white",
            linewidth=0.4,
            label=style["label"],
        )

    ax.set_title("Зависимость набранных очков от забитых голов по дивизионам", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Забитые голы за сезон, шт.", fontsize=11)
    ax.set_ylabel("Набранные очки за сезон, шт.", fontsize=11)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True)

    fig.savefig(output_dir / "scatter.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    rows = load_standings()
    summary = calc_points_summary(rows)
    ranked_teams, seasons_count = calc_team_totals(rows)
    best_season = find_best_single_season(rows)
    by_season = calc_points_by_season(rows)
    divisions = compare_divisions(rows)
    ppm_stats = calc_points_per_match(rows)
    numpy_stats = run_numpy_analysis(rows)

    report_text = format_report(
        rows,
        summary,
        ranked_teams,
        seasons_count,
        best_season,
        by_season,
        divisions,
        ppm_stats,
        numpy_stats,
    )
    print(report_text)
    save_report(report_text)
    plot_by_season(by_season)
    plot_by_team(ranked_teams)
    plot_distribution(rows)
    plot_scatter(rows)


if __name__ == "__main__":
    main()
