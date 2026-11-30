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
| 4 | Тест-план на основі ризиків, дослідницьке тестування, звіти про дефекти | [docs/lab04](docs/lab04/) |
| 5 | Модульне тестування, TDD і тестові дублери | [docs/lab05](docs/lab05/) |
| 6 | Мутаційне тестування, властивості, Testcontainers | [docs/lab06](docs/lab06/) |
| 7 | Тестування REST API, контрактне тестування | [docs/lab07](docs/lab07/) |
| 8 | E2E-тестування з Playwright | [docs/lab08](docs/lab08/) |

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

### Лабораторна робота № 4 — зміст

Застосунок оновлено до версії 0.4.0 (`app-lab04`). Звіти про дефекти: [issues з міткою bug](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues?q=is%3Aissue+label%3Abug), питання до замовника: [issues з міткою question](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues?q=is%3Aissue+label%3Aquestion).

- [01-test-plan.md](docs/lab04/01-test-plan.md) — тест-план випуску 0.4.0 на основі ризиків
- [02-session-1.md](docs/lab04/02-session-1.md) — сесія ХС-01: імпорт CSV
- [03-session-2.md](docs/lab04/03-session-2.md) — сесія ХС-02: консоль деканату
- [04-defects.md](docs/lab04/04-defects.md) — зведення дефектів і питань
- [05-root-cause.md](docs/lab04/05-root-cause.md) — аналіз першопричини «п'ять чому»
- [06-test-summary.md](docs/lab04/06-test-summary.md) — звіт про завершення тестування
- [test-data/](docs/lab04/test-data/) — файли для відтворення дефектів
- Шаблон звіту: [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)

### Лабораторна робота № 5 — зміст

Застосунок оновлено до версії 0.5.0 (`app-lab05`). Останні запуски CI з тестами й покриттям: [Actions → static-checks на main](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/actions/workflows/static-checks.yml?query=branch%3Amain), HTML-звіт покриття — артефакт `coverage-html`.

- [01-automation.md](docs/lab05/01-automation.md) — тестові випадки ЛР 3 як параметризовані тести з `xfail(strict=True)`
- [02-tdd.md](docs/lab05/02-tdd.md) — протокол TDD для Р-21 ([PR #32](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/pull/32), історія комітів)
- [03-doubles.md](docs/lab05/03-doubles.md) — тестові дублери для Р-20, дефекти #27–#30
- [04-coverage.md](docs/lab05/04-coverage.md) — аналіз покриття
- Код і тести: [retake.py](app/src/student_portal/retake.py), [app/tests/lab05/](app/tests/lab05/)

### Лабораторна робота № 6 — зміст

Застосунок оновлено до версії 0.6.0 (`app-lab06`). Інтеграційні тести на PostgreSQL виконуються в CI у завданні `tests`: [Actions → static-checks на main](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/actions/workflows/static-checks.yml?query=branch%3Amain).

- [01-mutation.md](docs/lab06/01-mutation.md) — мутаційний аналіз mutmut: 94,4 % → 100 %
- [02-properties.md](docs/lab06/02-properties.md) — властивості Hypothesis, експеримент зі стратегіями для дефекту #9
- [03-integration.md](docs/lab06/03-integration.md) — інтеграційні тести Р-22 з Testcontainers, дефекти #36–#39
- Тести: [app/tests/lab06/](app/tests/lab06/)

### Лабораторна робота № 7 — зміст

Застосунок оновлено до версії 0.7.0 (`app-lab07`). Тести API і контрактні тести виконуються в CI у завданні `tests`: [Actions → static-checks на main](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/actions/workflows/static-checks.yml?query=branch%3Amain).

- [01-api-tests.md](docs/lab07/01-api-tests.md) — тести ресурсів студентів і оцінок, таблиця доступу (дефекти #41–#46)
- [02-schemathesis.md](docs/lab07/02-schemathesis.md) — Schemathesis з двома ролями
- [03-contract.md](docs/lab07/03-contract.md) — контракт Pact сервісу деканату (#47, #48)
- Тести: [app/tests/lab07/](app/tests/lab07/), контракт: [pacts/dean-office-student-portal.json](app/tests/lab07/contract/pacts/dean-office-student-portal.json)

### Лабораторна робота № 8 — зміст

Застосунок оновлено до версії 0.8.0 (`app-lab08`). E2E-тести виконуються в CI у завданні `tests` після встановлення Chromium: [Actions → static-checks на main](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/actions/workflows/static-checks.yml?query=branch%3Amain).

- [01-scenarios.md](docs/lab08/01-scenarios.md) — сценарії Р-25 для трьох ролей, дефекти #50–#55
- [02-flakiness.md](docs/lab08/02-flakiness.md) — експеримент з нестабільністю
- [03-trace.md](docs/lab08/03-trace.md) — розбір трасування Playwright
- Тести і Page Object: [app/tests/lab08/](app/tests/lab08/)

## Використання ШІ

Інструмент: Claude (Anthropic).
Мета: підготовка документів лабораторної роботи № 1 (перелік дефектів вимог, вимоги до якості, реєстр ризиків, сценарії Gherkin, матриця простежуваності) та їх розміщення в репозиторії.
