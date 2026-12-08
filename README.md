# ML Literature Survey Dashboard

Read-only дашборд Streamlit по таблице «TanquarAI_Survey»: ML/DL для изображений керна.

## Запуск

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Открыть http://localhost:8501. Тесты: `.venv\Scripts\python.exe -m pytest -q tests` (сеть и ключ не нужны).

## Google access

1. В Google Cloud создать проект и включить **Google Sheets API**.
2. Создать service account (роли не нужны) и ключ в формате JSON.
3. Сохранить ключ как `.secrets/service_account.json` (папка в `.gitignore`).
4. Поделиться таблицей с email service account с ролью «Читатель».

Приложение запрашивает только scope `spreadsheets.readonly`.

## Переменные окружения (необязательные)

| Переменная | Назначение | По умолчанию |
|---|---|---|
| `SPREADSHEET_ID` | ID таблицы | текущая таблица (см. `src/config.py`) |
| `GOOGLE_SERVICE_ACCOUNT_FILE` | путь к ключу | `.secrets/service_account.json` |
| `CACHE_TTL_SECONDS` | интервал обновления кэша | `600` |

## Как добавлять записи

- Добавляйте строки в существующие листы с новым уникальным ID. Код менять не нужно: нажмите **Refresh data**.
- Не переименовывайте листы и обязательные столбцы (список в `src/config.py`); новые столбцы добавлять можно.
- Пропуск: `Not reported` или пустая ячейка. Не пишите 0 вместо отсутствующего значения.
- Метрики — доли от 0 до 1 (`0,932`), не проценты.
- Подмножество и постобработку лучше указывать в необязательных столбцах `Subset` и `Postprocessing` листа Performance Metrics. Без них распознаются только фразы «first/second/third subset» и «after applying the smoothing» в `Notes`.
- Задачи в Literature Database перечисляются через запятую.
- Для подписи статьи можно добавить необязательный столбец `Title` в Literature Database; без него подпись — «первый автор et al. (год)».
- Признак «размечен / не размечен» берётся из `Annotation source` листа Dataset & Annotation.

## Названия вместо ID

- Переключатель **Show names instead of IDs** в боковой панели заменяет ID в таблицах на названия: модель — `Model · Backbone` (без повтора backbone), статья — `Title` или «автор et al. (год)», датасет — `Dataset name`.
- Кнопка **ID columns** у таблицы задаёт режим отдельной колонки: ID, Name или Both. Переключатель в боковой панели сбрасывает эти настройки.
- Собственный ключ таблицы (например `Model_ID` в списке моделей) остаётся ID. Если два ID дают одно название, к нему добавляется ID.
- CSV содержит показанную таблицу и исходные ID заменённых колонок.

## Сравнение моделей (Compare models)

- Выбор статей, моделей и метрики; условия: разметка, режим обучения, датасет, subset, postprocessing, Pretrained, Variation, Backbone. Пустой выбор — всё.
- Каждая точка — одна запись результата, ничего не усредняется. Раскраска и разбивка по режиму, статье, датасету или разметке.
- Если записи различаются по статье, датасету, разметке или условиям, это показано над графиком; фильтры сужают сравнение до похожих условий.
- Страница Performance по-прежнему сравнивает только внутри одной статьи.

## Устройство

`app.py` (навигация, фильтры, кэш, подписи) → `views/` (7 страниц) → `src/components/ui.py` (блоки, цвета, таблицы) → `src/analytics` (расчёты без UI: `survey`, `performance`, `compare`, `labels`) → `src/data` (чтение, разбор, проверки).
Значения хранятся строками как в источнике; числа разбираются там, где используются. Метрики не усредняются. Сравнение между статьями — только на странице Compare models, с предупреждениями о различиях условий.
Оформление: тема и палитра — `.streamlit/config.toml` (светлая и тёмная), блоки страниц — `ui.page` / `ui.block`.

Подробнее: `docs/DATA_AUDIT.md`, `docs/DASHBOARD_SPECIFICATION.md`, `docs/DATA_DICTIONARY.md`.
