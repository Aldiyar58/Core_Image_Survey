# Progress

## 2026-12-07 — VAN
- Прочитано `First_Promt.md`, определён Level 4, создан Memory Bank.
- Проверено: `.venv/pyvenv.cfg` (3.12.2), `pip list` (только pip).
- Google Sheets ещё не читался.

## 2026-12-07 — PLAN
- Sheets MCP заблокирован Google; читаем через service account (удалён лишний `/` в начале файла ключа).
- Прочитаны 7 листов; проверены пропуски и связи (висячих ссылок нет). Таблица не изменялась.
- Установлены streamlit, plotly, pandas, gspread, pytest; импорт проверен.
- Созданы .gitignore, docs/DATA_AUDIT.md, docs/DASHBOARD_SPECIFICATION.md, план в tasks.md.

## 2026-12-07 — BUILD
- Одобрение спецификации: запуск /build.
- Фазы 1-3 (загрузка, разбор, аналитика): pytest 36 passed. Фаза 4 (UI): всего 52 passed. Финальный прогон: 52 passed in 11.51s
- Сначала pytest падал на импорте: часть файлов отклонил хук; после повторной записи прошёл.
- Реальная таблица: 2/3/5/5/12 записей, 11 значений Accuracy, 6 групп, 4 пары; содержимое таблицы совпадает с первым чтением.
- Визуально в Chrome (светлая тема): все 6 страниц, ошибок консоли на gaps нет. Тёмная тема не проверена.
- Команды: pytest -q tests; streamlit run app.py (localhost:8501).

## 2026-12-08 — ARCHIVE
- pytest -q tests: 52 passed.
- Задача ml-survey-dashboard: COMPLETE, `archive/archive-ml-survey-dashboard.md`.

## 2026-12-08 — VAN (dashboard-redesign-compare)
- Задача: редизайн, страница сравнения моделей, ID → названия в таблицах. Level 3.
- Просмотрены размеры модулей и `docs/DATA_DICTIONARY.md`; код не менялся.

## 2026-12-08 — PLAN (dashboard-redesign-compare)
- Прочитан весь код UI/аналитики; реальная таблица прочитана через service account (без изменений).
- Найдено: нет столбца названия статьи; `Metrics.Model` расходится с листом моделей; D003 без имени; D001 `Not labeled`.
- Проверены API Streamlit 1.68 (container border, badge, pills, popover, segmented_control).
- План и 3 creative-компонента записаны в tasks.md.

## 2026-12-08 — CREATIVE (dashboard-redesign-compare)
- Созданы creative-redesign.md, creative-labels.md, creative-compare.md.
- Проверено в установленном Streamlit: темы `[theme.light]`/`[theme.dark]`, `chartCategoricalColors`, `borderColor`, цвета бейджей.
- Палитра — из reference palette skill dataviz (уже валидирована); валидатор не перезапускался.

## 2026-12-08 — BUILD (dashboard-redesign-compare)
- Команды: `pytest -q tests` (по фазам и финально), `streamlit run app.py` (localhost:8501, остановлен), проверка в Chrome.
- Тесты: 52 → 103 passed. Красные прогоны до кода: labels, тумблер, compare, config. Тесты фильтров страниц и «все страницы с названиями» написаны после кода.
- Chrome, тёмная тема: все 7 страниц; Compare — Color by/Split by; тумблер названий, меню ID columns (Name/Both) на живых данных.
- Chrome, светлая тема (переключение через меню без перезагрузки): Overview, Data & Labels, Models, Compare, Gaps. Papers и Performance в светлой теме не снимались, только открывались.
- Найдено и исправлено в браузере: тёмный CSS блоков оставался после переключения на светлую тему; тёмный прямоугольник фона у графиков; наложение подписей значений; «5 models» в pivot при 4 со значениями.
- Консоль браузера: ошибок нет на всех страницах после начала отслеживания. Лог сервера: только ConnectionResetError asyncio (Windows, при перезагрузке вкладки).
- Не проверено: скачивание CSV кликом (содержимое CSV покрыто test_labels), Refresh data на живых данных, производительность.
- Известное ограничение: при Split by = Paper в каждой панели видны пустые строки моделей другой статьи (общая ось y — сознательно, для Split by режим).
- Палитра взята из reference palette dataviz; валидатор не перезапускался.
- Документация: README (названия, Compare, устройство), DASHBOARD_SPECIFICATION (раздел изменений, «вне объёма» исправлен).

## 2026-12-08 — REFLECT (dashboard-redesign-compare)
- Создан reflection/reflection-dashboard-redesign-compare.md.

## 2026-12-08 — ARCHIVE (dashboard-redesign-compare)
- Задача COMPLETE, `archive/archive-dashboard-redesign-compare.md`.

## 2026-12-08 — VAN (tables-cache-polish)
- Задача: страница Tables (все листы, включая Feature Extraction / Label Generation), кэш и первая загрузка, Split by = Paper, одна точка → текст, проверка палитры. Level 3.
- Прочитаны app.py, views/data_labels.py, src/data/google_sheets.py, рефлексии. Код не менялся, тесты не запускались.
- Решения пользователя: новая страница Tables; все доработки из рефлексии.

## 2026-12-08 — PLAN (tables-cache-polish)
- Прочитаны ui.py, loader.py, config.py, views/compare.py, models.py, performance.py, tests/test_app.py.
- Версии: gspread 6.2.1 (есть values_batch_get), Streamlit 1.68.0, Node v24.14.1; validate_palette.js найден в bundled-skills dataviz.
- PoC (живая таблица, только чтение): текущий fetch_raw 8.2 с; лёгкие метаданные 0.35 с + values_batch_get 0.4 с; build_dataset совпадает по всем 7 таблицам.
- План C1–C6 записан в tasks.md; creative нужен только для страницы Tables. Код не менялся, pytest не запускался.

## 2026-12-08 — CREATIVE (tables-cache-polish)
- Проверены API Streamlit 1.68.0: st.dataframe (on_select, single-row, row_height), TextColumn (width, без переноса), st.tabs (рисует все вкладки), segmented_control (wrap).
- Создан creative/creative-tables.md: 5 решений (выбор листа, фильтры, поиск, длинный текст, навигация), состояния, тесты. Код не менялся.

## 2026-12-08 — BUILD (tables-cache-polish)
- Команды: `pytest -q tests` по фазам (104 → 107 → 110 → 126 → 129 → 132 passed); живой `fetch_raw` и пошаговые замеры; `streamlit run app.py --logger.level info` (остановлен); `node validate_palette.js` (light/dark, adjacent и all pairs); Chrome.
- Перед каждой фазой тесты падали (красный прогон), кроме исправлений вида после браузера (Compare spacing/легенда/диапазон y).
- Хук Fact-Forcing отклонял первые правки файлов; одна отклонённая правка в паре дала временно 10 падений (вызов без определения) — повторена.
- README: разделы Tables, Загрузка, Split by Paper, одна точка; «8 страниц».
- Палитра не проходит all-pairs; пользователь решил оставить как есть (ограничение в README).

## 2026-12-08 — REFLECT (tables-cache-polish)
- Создан `reflection/reflection-tables-cache-polish.md`: сравнение с планом, отклонения (кэш OAuth-клиента сверх плана, «Empty: …» в карточке), уроки, непроверенное.
- Код и тесты не менялись; команды не запускались (последний прогон BUILD: 132 passed).

## 2026-12-08 — ARCHIVE (tables-cache-polish)
- Задача COMPLETE, `archive/archive-tables-cache-polish.md`. tasks.md и activeContext.md сброшены для следующей задачи.
