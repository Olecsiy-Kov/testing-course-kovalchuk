# Тестування програмного забезпечення — наскрізний проєкт

**Виконавець:** Ковальчук Олексій В.  
**Група:** КНТІТ 63М

## Обраний застосунок

Навчальний вебзастосунок **«Система управління студентами»** — облік студентів і їхніх оцінок на факультеті. Має REST API та вебінтерфейс; ролі: адміністратор (деканат), викладач, студент. Застосунок веде записи студентів, приймає бали викладачів, автоматично переводить їх в оцінки ECTS і формує відомості успішності груп у PDF та XLSX.

## Попередній вибір технологій для курсу

| Призначення | Інструмент |
| --- | --- |
| Мова програмування | Python 3.13 |
| Модульні та інтеграційні тести | pytest, pytest-parametrize, httpx |
| Сценарії приймання (Gherkin) | behave або pytest-bdd |
| UI-тести | Playwright |
| Навантажувальні тести | Locust |
| Перевірка безпеки | OWASP ZAP (baseline scan) |
| Мутаційне тестування | mutmut |
| Середовище | Docker, Docker Compose |

## Лабораторні роботи

| № | Тема | Тека |
| --- | --- | --- |
| 1 | Аналіз вимог і ризиків навчального вебзастосунку | [docs/lab01](docs/lab01/) |
| 2 | Статичне тестування коду і контрольні точки якості | [docs/lab02](docs/lab02/) |
| 3 | Проєктування тестових випадків | [docs/lab03](docs/lab03/) |

### Лабораторна робота № 1 — зміст

- [01-requirements-review.md](docs/lab01/01-requirements-review.md) — статичне тестування вимог
- [02-quality-requirements.md](docs/lab01/02-quality-requirements.md) — характеристики та вимірювані вимоги до якості
- [03-risk-register.md](docs/lab01/03-risk-register.md) — реєстр ризиків
- [04-traceability.md](docs/lab01/04-traceability.md) — матриця простежуваності
- [acceptance/](docs/lab01/acceptance/) — критерії приймання у форматі Gherkin

### Лабораторна робота № 2 — зміст

Запит на злиття для рецензування: [feature/group-report → main](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/pull/1) (лишається відкритим і заблокованим).

- [01-code-review.md](docs/lab02/01-code-review.md) — рецензія запиту на злиття
- [02-static-analysis.md](docs/lab02/02-static-analysis.md) — посилена конфігурація Ruff і розбір зауважень
- [03-sast.md](docs/lab02/03-sast.md) — Semgrep, taint-правило і власне правило
- [04-quality-gates.md](docs/lab02/04-quality-gates.md) — контрольні точки якості на трьох рівнях
- Конфігурація: [app/pyproject.toml](app/pyproject.toml), [.pre-commit-config.yaml](.pre-commit-config.yaml), [.github/workflows/static-checks.yml](.github/workflows/static-checks.yml), [rules/](rules/)

### Лабораторна робота № 3 — зміст

Застосунок оновлено до версії 0.3.0 (`app-lab03`).

- [01-ep-bva.md](docs/lab03/01-ep-bva.md) — класи еквівалентності та граничні значення (Р-08)
- [02-decision-table.md](docs/lab03/02-decision-table.md) — таблиця рішень (Р-17)
- [03-state-transitions.md](docs/lab03/03-state-transitions.md) — переходи станів (Р-18)
- [04-summary.md](docs/lab03/04-summary.md) — покриття, знайдені відмови, питання до замовника
- Простежуваність доповнено: [docs/lab01/04-traceability.md](docs/lab01/04-traceability.md), ризики РП-13, РП-14 у [реєстрі](docs/lab01/03-risk-register.md)

## Використання ШІ

Інструмент: Claude (Anthropic).
Мета: підготовка документів лабораторної роботи № 1 (перелік дефектів вимог, вимоги до якості, реєстр ризиків, сценарії Gherkin, матриця простежуваності) та їх розміщення в репозиторії.
