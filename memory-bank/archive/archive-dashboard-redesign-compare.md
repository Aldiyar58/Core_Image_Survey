# TASK ARCHIVE: dashboard-redesign-compare

## METADATA
- Task ID: dashboard-redesign-compare
- Уровень: 3 (фича: UI + аналитика, нужны дизайн-решения; архитектура данных не менялась)
- Создана и архивирована: 2026-12-08
- Предыдущая задача: `archive-ml-survey-dashboard.md`

## SUMMARY
Редизайн дашборда (блоки, акценты разделов, светлая и тёмная темы), новая страница Compare models для сравнения моделей внутри и между статьями, замена ID на названия в таблицах (глобально и по колонке). Тесты: 52 → 103 passed.

## REQUIREMENTS
1. Редизайн: видимые блоки-регионы, сдержанные цвета; самостоятельно найти и исправить недочёты.
2. Сравнение моделей на графиках — внутри одной статьи и между статьями, даже при разных датасетах и условиях, с предупреждениями.
3. Фильтры сравнения: размечен датасет или нет (`Annotation source`), режим обучения и т.д.; по умолчанию всё.
4. Выбор конкретных статей и моделей.
5. Тумблер ID → названия для таблиц; замена в отдельной колонке (главный случай — модель + backbone).

## IMPLEMENTATION
Новые модули:
- `src/analytics/labels.py` — `model_label` (без повтора backbone), `paper_label` (`Title`, иначе «автор et al. (год)»), `label_maps` (по нефильтрованным таблицам, коллизии → суффикс ID), `id_columns` (своя PK не заменяется), `relabel` (режимы id/name/both; CSV = показанное + исходные ID), `option_label`.
- `src/analytics/compare.py` — `comparison_view` (запись + условия, разметка, Pretrained, Variation, подписи; join через де-дублированные lookup), `select`, `with_metric` (только 0–1), `comparability` (warning: статьи, датасеты, разметка; info: режимы, subset, postprocessing, повторы, пропуски), `pivot_values` (все значения через « / »).
- `views/compare.py` — блок выбора (статьи → модели → метрика, свёрнутые условия, бейджи, сброс), блок сопоставимости, dot plot (Color by / Split by, подписи сверху/снизу), pivot, записи.

Изменения:
- `src/components/ui.py` — `page`, `block` (контейнер с рамкой, фон `color-mix(currentColor)`), `kpis`, 8-слотная палитра, `color_map`/`symbol_map`, `accent` по разделу, `heatmap` (1×1 → таблица), `table_with_download(own=...)` с popover «ID columns», прозрачный фон графиков.
- `app.py` — подписи, тумблер `show_names`, «ID · название» в фильтрах, иконки и группа Compare в навигации.
- Все 6 страниц переведены на блоки; добавлены фильтры Pretrained/Variation (Models), режима обучения (Performance), ссылка на Compare.
- `src/config.py` — пустая переменная окружения даёт значение по умолчанию.
- `.streamlit/config.toml` — `[theme.light]` / `[theme.dark]`, `chartCategoricalColors`.

Отклонения от creative: фон блоков и обводка точек не зависят от темы в Python (при смене темы скрипт не перезапускается); в светлой теме блоки серые на белом.

## TESTING
- Новые: `tests/test_labels.py` (15), `tests/test_compare.py` (16); в `test_app.py` — тумблер, переопределение колонки, Compare (предупреждения, сопоставимый выбор, зависимость моделей от статей, Color/Split), все страницы с названиями, фильтры страниц; в `test_data.py` — config env.
- Красный прогон до кода: labels, тумблер, compare, config. После кода: фильтры страниц, «все страницы с названиями».
- Итог: `pytest -q tests` — 103 passed.
- Chrome: тёмная тема — все 7 страниц; светлая — Overview, Data & Labels, Models, Compare, Gaps; тумблер и ID columns (Name/Both) на живых данных; консоль без ошибок.
- Найдено в браузере и исправлено: устаревший CSS темы, фон графиков, наложение подписей, «5 models» в pivot.
- Не проверено: CSV кликом, Refresh data, Papers/Performance в светлой теме, производительность, валидатор палитры.

## LESSONS LEARNED
- Стили, зависящие от темы, — через CSS, наследующий цвета темы, а не через `st.context.theme`.
- Визуальная проверка после UI-правок обязательна: AppTest не ловит ни один из 4 найденных дефектов.
- Межстатейное сравнение работает только с видимыми предупреждениями, разделёнными на warning и info.
- При гейте на запись — по одному файлу; параллельный пакет из 6 файлов был отклонён целиком (урок прошлой задачи повторно нарушен).

## ОТКРЫТЫЕ ПУНКТЫ
- Split by = Paper: пустые строки моделей другой статьи в каждой панели.
- Кэширование `label_maps` и `comparison_view`.
- strip plot при одной точке → значение текстом.
- Валидатор палитры для 8 слотов в обеих темах.
- С прошлой задачи: медленная первая загрузка, git не инициализирован, вопросы к данным (`docs/DATA_AUDIT.md`, раздел 5).

## REFERENCES
- `memory-bank/reflection/reflection-dashboard-redesign-compare.md`
- `memory-bank/creative/creative-redesign.md`, `creative-labels.md`, `creative-compare.md`
- `README.md` (названия, Compare, устройство), `docs/DASHBOARD_SPECIFICATION.md` (раздел «Изменения 2026-12-08»)
