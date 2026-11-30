# Зведення дефектів і питань

Усі звіти: [issues з міткою bug](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues?q=is%3Aissue+label%3Abug), питання: [issues з міткою question](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues?q=is%3Aissue+label%3Aquestion).

## Дефекти

| Issue | Заголовок | Вимога | Джерело | Серйозність | Пріоритет | Статус |
| --- | --- | --- | --- | --- | --- | --- |
| [#5](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/5) | Виправлення оцінки приймається з датою, ранішою за дату виставлення | Р-08 | ЛР 3: ТВ-EP-02, ТВ-BVA-05 | середня | **низький** | Новий |
| [#6](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/6) | Виправлення в останній (14-й) день строку відхиляється | Р-08 | ЛР 3: ТВ-BVA-08 | висока | високий | Новий |
| [#7](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/7) | `correct_grade` приймає дробові бали | Р-08 | ЛР 3: ТВ-EP-06 | середня | **низький** | Новий |
| [#8](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/8) | `correct_grade` з рядком падає з `TypeError` | Р-08 | ЛР 3: ТВ-EP-07 | низька | низький | Новий |
| [#9](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/9) | Fx і середнє ≥ 90 — підвищена стипендія | Р-17 | ЛР 3: ТВ-DT-07 | висока | високий | Новий |
| [#10](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/10) | Оцінку можна виставити студенту в академвідпустці та випускнику | Р-18 | ЛР 3: ТВ-ST-08, ТВ-ST-19; ХС-02 | висока | **середній** | Новий |
| [#11](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/11) | Випускника можна відрахувати | Р-18 | ЛР 3: ТВ-ST-16; ХС-02 | висока | високий | Новий |
| [#12](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/12) | Імпорт CSV з BOM відхиляється | Р-19 | ХС-01 | висока | високий | Новий |
| [#13](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/13) | Імпорт не обрізає пробіли в прізвищі та імені | Р-19 | ХС-01 | середня | середній | Новий |
| [#14](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/14) | Дублікат email у різному регістрі не виявляється | Р-19, Р-02 | ХС-01 | висока | високий | Новий |
| [#15](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/15) | Імпорт з помилкою все одно додає попередні рядки | Р-19 | ХС-01 | **критична** | високий | Новий |
| [#16](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/16) | Технічне повідомлення для файлу у Windows-1251 | Р-19 | ХС-01 | низька | **високий** | Новий |
| [#17](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/17) | Повтор у файлі повідомляється як «уже є в групі» | Р-19 | ХС-01 | низька | низький | Новий |
| [#18](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/18) | Номер 0 / від'ємний обирає останній пункт (0 = «випустити») | Правила консолі, Р-18 | ХС-02 | **критична** | високий | Новий |
| [#19](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/19) | Дві консолі: зміни основного застосунку губляться | Р-13 (неявна цілісність) | ХС-02 | висока | **середній** | Новий |
| [#20](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/20) | Технічні повідомлення Python у консолі деканату | Правила консолі | ХС-02 | низька | низький | Новий |

**Разом:** 16 дефектів — 7 з ЛР 3 (10 тестів «не пройдено» згруповано: ТВ-EP-02 і ТВ-BVA-05 → #5; ТВ-ST-08 і ТВ-ST-19 → #10), 6 із сесії ХС-01, 3 із ХС-02.

**Серйозність ≠ пріоритет** (виділено жирним):

- **#16**: серйозність низька (дані не змінюються, лише незрозуміле повідомлення), пріоритет високий — Excel в українській локалі зберігає CSV саме у Windows-1251, тож деканат натраплятиме на це щоразу.
- **#5, #7**: серйозність середня (порушення Р-08), пріоритет низький — через інтерфейс не відтворюються, бо консоль виправляє поточною датою і приймає лише цілі бали.
- **#10, #19**: серйозність висока, пріоритет середній — сценарій рідкісний і має організаційний обхідний шлях.

## Питання до замовника

| Issue | Вимога | Питання | Чому специфікація неоднозначна |
| --- | --- | --- | --- |
| [#21](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/21) | Р-17 | Чи отримує стипендію студент не зі статусом «навчається»? | «Стипендію визначають … для студентів зі статусом „навчається“» — не зрозуміло, умова це чи опис. ТВ-DT-20 з ЛР 3 |
| [#22](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/22) | Р-19 | Рядок з пробілів або `;;;` — порожній чи помилка? | «Порожні рядки пропускаються» не визначає «порожній» |
| [#23](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/23) | Р-19 | Що з рядком, де менше або більше 4 колонок? | Описано лише заголовок |
| [#24](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/24) | Р-19, Р-15 | Чи перевіряти формат email? | Р-19 вимагає лише непорожній унікальний email |
| [#25](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/25) | Р-19 | Чи можна повторно видавати ID видаленого студента? | «Наступні вільні ідентифікатори» допускає два тлумачення |
