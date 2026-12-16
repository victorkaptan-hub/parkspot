# Project Portfolio: ParkSpot

## Команда
| Учасник | Роль |
|---------|------|
| Каптан Віктор Миколайович | Project Lead / Analyst / Developer / Tester |

## Репозиторій
- GitHub: https://github.com/victorkaptan-hub/parkspot
- CI Status: ![CI Badge](https://github.com/victorkaptan-hub/parkspot/actions/workflows/ci.yml/badge.svg)
- Дошка проєкту: https://github.com/users/victorkaptan-hub/projects/1

## Артефакти за лабораторними роботами
| ЛР | Тема | Документи/Артефакти | Посилання |
|----|------|---------------------|-----------|
| ЛР1 | Ідея та середовище | Бріф, Бачення, Специфікація v0.1, Команда | docs/ |
| ЛР2 | Вимоги (SRS) | SRS.docx, User_Stories.docx, GitHub Issues | docs/, docs/issues/ |
| ЛР3 | Планування (Agile) | project_plan.docx, діаграма Ганта, Kanban | docs/, docs/diagrams/gantt.png |
| ЛР4 | BPMN | BPMN-діаграма бронювання паркомісця | docs/diagrams/ |
| ЛР5 | Архітектура (UML) | Use Case, Class, Sequence | docs/diagrams/ |
| ЛР6 | Розробка (Git) | feature-гілки, Pull Requests, історія комітів | git log |
| ЛР7 | Метрики та рефакторинг | PR з рефакторингом, метрики radon до/після (CC методу reserve 18 → 1) | src/parkspot/ |
| ЛР8 | Тестування | test_plan.docx, unit-тести (97), покриття 100 % | docs/, tests/ |
| ЛР9 | CI/CD | GitHub Actions workflow, badge | .github/workflows/ci.yml |

## Ключові рішення проєкту
- SQLite зі стандартної бібліотеки замість зовнішніх залежностей.
- Перевірки винесено в окремий модуль validation.py, а метод reserve розбито на короткі кроки.
- Поточний час передається в сервіс як параметр – тести з фіксованою датою.
- Інтервали бронювань зберігаються як ISO-рядки, перетин перевіряє метод Reservation.overlaps.
- Сховище інкапсульоване в SqliteRepository – його можна замінити без зміни сервісу.
