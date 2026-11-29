# Розбір знахідок SAST

Semgrep на Windows не працює нативно, тому його запущено в Docker (образ `semgrep/semgrep`). Це те саме, що `uvx semgrep scan` у WSL або завдання `sast` у CI:

```powershell
docker run --rm -v "${PWD}:/src" -w /src semgrep/semgrep semgrep scan --config p/python --metrics=off app/
```

| Гілка | `p/python` (151 правило) | `rules/` (2 правила) | Ruff S |
| --- | --- | --- | --- |
| `main` | 0 | 0 | 0 (S101 у тестах придушено) |
| `review-preview` | 1 | 1 | 3 (S105, S602, S110) |

## Знахідки на `review-preview`

| № | Інструмент і правило | Місце | Статус | Обґрунтування і дії |
| --- | --- | --- | --- | --- |
| 1 | Ruff S105 | `report.py`, р. 19, `SMTP_PASSWORD` | Справжня вразливість | Пароль у коді потрапляє в історію Git і доступний кожному з доступом до репозиторію (CWE-798). Перенести в змінну середовища або сховище секретів. Пароль, що вже потрапив в історію, вважати скомпрометованим і змінити |
| 2 | Ruff S602, Semgrep `python.lang.security.audit.subprocess-shell-true` | `report.py`, р. 79–81, `export_pdf` | Справжня вразливість | Команда для `soffice` збирається з f-рядка з `path`, а ім'я файлу містить назву дисципліни з `input()` у `cli.py`. Ввід `x; rm -rf ~` виконає довільну команду (CWE-78). Обидва інструменти знайшли **місце**, але жоден не довів, що дані недовірені: вони реагують на сам `shell=True`. Дія: передавати команду списком аргументів без `shell=True` |
| 3 | Ruff S110 | `report.py`, р. 84–85 | Справжній дефект (не вразливість у вузькому сенсі) | `except Exception: pass` ховає збої, зокрема відмову `soffice` і помилки ін'єкції. Для безпеки це погано: атаку не видно в журналах (OWASP A09). Дія: ловити конкретні винятки і журналювати |
| 4 | власне правило `shell-command-from-fstring` | `report.py`, р. 79–83 | Справжня вразливість | Та сама проблема, що й № 2, але правило вужче: спрацьовує лише тоді, коли команду зібрано з f-рядка. Тому шуму менше, ніж у загального `subprocess-shell-true`, яке спрацює й на сталу команду `subprocess.run("ls", shell=True)` (там це був би **прийнятий ризик**) |
| 5 | gitleaks `generic-api-key` | `report.py`, р. 19 | Справжня вразливість (та сама, що № 1); **хук її пропустив** | Прямий запуск `gitleaks dir app/src` і `gitleaks git --log-opts="main..feature/group-report"` знаходять пароль (1 витік, ентропія 3,6). Але `pre-commit run gitleaks --all-files` на `review-preview` дає `Passed`: хук запускає `gitleaks git --pre-commit --staged` і перевіряє лише **проіндексовані** зміни, а `--all-files` на це не впливає. Коміти запиту створено в іншому клоні й отримано через `fetch`, тому хук для них не запускався ніколи. Дія: додати gitleaks у CI зі скануванням історії запиту |

## Правило `input-to-shell`

```powershell
docker run --rm -v "${PWD}:/src" -w /src semgrep/semgrep semgrep scan --config rules/input-to-shell.yml --metrics=off app/
```

**Результат на `review-preview`: 0 знахідок, хоча вразливість є.**

Шлях даних:

1. **Джерело** (source): `cli.py`, р. 69 — `course = input("Дисципліна: ").strip()`.
2. `cli.py`, р. 71 — `export_csv(rows, f"{group.name}-{course}")` → у `report.py` `path = REPORTS_DIR / f"{name}.csv"`, повертається `Path`.
3. `cli.py`, р. 74 — `export_pdf(path)`.
4. **Стік** (sink): `report.py`, р. 79–80 — `subprocess.run(f"... {path}", shell=True)`.
5. **Санітизатора** (функції, що очищає дані, наприклад `shlex.quote` або перевірка за списком дисциплін) на шляху немає.

Чому правило нічого не знайшло:

- **Міжфайловий і міжпроцедурний потік.** Безкоштовний Semgrep (Community Edition) відстежує забруднення лише в межах однієї функції. Тут джерело в `cli.run`, а стік у `report.export_pdf`, в іншому файлі. Значення двічі проходить через параметри й повернення функцій (`export_csv` → `path` → `export_pdf`). Міжфайловий taint-аналіз є лише в Semgrep Pro (`--pro`).
- Навіть усередині однієї функції шаблон `subprocess.run($CMD, ..., shell=True, ...)` вимагає, щоб `shell=True` був у тому ж виклику, а `$CMD` (f-рядок) містив забруднене значення. Це виконується, але джерела у файлі `report.py` немає.

Це приклад **хибнонегативного результату** (п. 6.5 лекції): відсутність знахідок не означає відсутність вразливості. Правило залишено в `rules/` і в CI. Воно нічого не знаходить, але знайде, якщо хтось напише `input()` і `subprocess.run(..., shell=True)` в одній функції.

## Власне правило `shell-command-from-fstring`

`rules/shell-command-from-fstring.yml`:

```yaml
rules:
  - id: shell-command-from-fstring
    languages: [python]
    severity: ERROR
    message: >-
      Команду оболонки зібрано з f-рядка і запущено з shell=True. Змінна частина
      f-рядка може містити метасимволи оболонки (CWE-78). Передайте команду
      списком аргументів без shell=True.
    metadata:
      cwe: "CWE-78: OS Command Injection"
    pattern-either:
      - pattern: subprocess.$FUNC(f"...", ..., shell=True, ...)
      - patterns:
          - pattern-inside: |
              $CMD = f"..."
              ...
          - pattern: subprocess.$FUNC($CMD, ..., shell=True, ...)
```

- `$FUNC` покриває `run`, `call`, `check_call`, `check_output`, `Popen`.
- Друга гілка `pattern-either` ловить випадок, коли f-рядок спершу присвоюють змінній, а потім передають у `subprocess`.

| Гілка | Результат |
| --- | --- |
| `main` | 0 знахідок (`subprocess` у коді немає) |
| `review-preview` | 1 знахідка: `report.py`, р. 79–83, `export_pdf` |

Разом з `p/python` у режимі `--error` (як у CI) на `main` код виходу 0, на `review-preview` — 1, тож завдання `sast` заблокує злиття.
