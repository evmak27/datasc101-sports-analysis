# Анализ статистики английского футбола (2004-2023)

Итоговый проект по курсу "Основы компьютерных наук и ИИ (DataSc101)".

- Автор: Максимов Евгений Александрович
- Тема: Спорт
- Исследовательский вопрос: Какие команды и сезоны набирают больше очков?
- Вычисляемая метрика: очки / матчи (`points / played`)
- Публичный дашборд Yandex DataLens: https://datalens.yandex/3lctx49vbioyl

## Датасет

В файле `data/source.csv` собраны итоговые таблицы двух высших дивизионов Англии (`Premier League` и `Championship`) за 20 сезонов с 2004 по 2023 год (880 строк, 63 команды, без пропусков).

Первоисточник (открытая база Fjelstul English Football Database на GitHub):
https://raw.githubusercontent.com/jfjelstul/englishfootball/master/data-csv/standings.csv

Из исходного файла взяты все строки за сезоны `2004-2023` для 1-го и 2-го дивизионов (`tier` 1 и 2), структура столбцов сохранена без изменений.

## Структура проекта

```text
datasc101_sports_analysis/
├── README.md
├── report.md
├── data/
│   └── source.csv
├── src/
│   ├── load_data.py
│   └── analysis.py
├── results/
│   └── answers.txt
├── charts/
│   ├── by_season.png
│   ├── by_team.png
│   ├── distribution.png
│   └── scatter.png
└── dashboard/
    ├── LINK.txt
    └── dashboard.png
```

## Установка зависимостей и запуск

Используются только стандартный Python (`csv`, `pathlib`), `numpy` и `matplotlib`.

Установка библиотек:

```bash
pip install numpy matplotlib
```

Запуск расчета и генерации графиков из корня проекта:

```bash
python src/analysis.py
```

После запуска скрипт выводит расчеты в консоль, обновляет `results/answers.txt` и сохраняет 4 графика в папку `charts/`.

## Дашборд

Интерактивный дашборд собран в Yandex DataLens на основе `data/source.csv` с двумя вычисляемыми полями (`Очки за матч` и `Доля побед`), четырьмя графиками и двумя фильтрами (`Дивизион` и `Команда`).

- Ссылка (открыта без авторизации): https://datalens.yandex/3lctx49vbioyl
- Скриншот: `dashboard/dashboard.png`
