![CI](https://github.com/victorkaptan-hub/parkspot/actions/workflows/ci.yml/badge.svg)

# ParkSpot

Консольний застосунок для обліку паркомісць і бронювань на інтервал часу.
Навчальний наскрізний проєкт з дисципліни «Інженерія програмного забезпечення».

## Статус

Проєкт у розробці. Поточний спринт – Sprint 1.

## Використання

Команди запускають з каталогу `src`; дата й час мають формат `РРРР-ММ-ДД ГГ:ХХ`:

```
cd src
python -m parkspot add-space A-12 ev 25
python -m parkspot reserve 1 "aa 1234-bb" "2026-12-20 10:00" "2026-12-20 13:30"
python -m parkspot cancel 1
```

## Architecture

- [BPMN: бронювання паркомісця](docs/diagrams/bpmn_reserve_space.png)
- [UML Use Case](docs/diagrams/use_case.png)
- [UML Class](docs/diagrams/class_diagram.png)
- [UML Sequence: бронювання місця](docs/diagrams/sequence_reserve_space.png)

## Тестування

```
pip install -r requirements.txt
python -m pytest --cov=parkspot
flake8 src tests --max-line-length=100
```
