# TASK ARCHIVE: ml-survey-dashboard

## METADATA
- Task ID: ml-survey-dashboard
- Уровень: 4
- Создана: 2026-12-07; архивирована: 2026-12-08

## SUMMARY
Read-only дашборд Streamlit из 6 страниц по таблице «TanquarAI_Survey», с аудитом данных, спецификацией, словарём данных и README.

## REQUIREMENTS
Задание — `First_Promt.md`: discovery, спецификация, одобрение пользователя, реализация, проверка, документация. Подробности — `docs/DASHBOARD_SPECIFICATION.md`.

## IMPLEMENTATION
Поток: Google Sheets (service account, scope `spreadsheets.readonly`) → `src/data` (google_sheets, loader, parsing, validation) → `src/analytics` (survey, performance; без Streamlit) → `src/components/ui.py` → `views/` (overview, papers, models, data_labels, performance, gaps); вход — `app.py`, настройки — `src/config.py`.

Стек: Python 3.12.2, streamlit 1.68.0, plotly 7.2.0, pandas 3.1.2, gspread 6.2.1, pytest 9.2.0.

Решения creative-фаз:
- Группы сравнения: необязательные столбцы Subset/Postprocessing, иначе узкий разбор Notes.
- UI/UX: тема и общие компоненты, глобальные фильтры в `app.py`, палитра из 3 цветов.

Отклонения от спецификации (не реализовано):
- локальные фильтры Pretrained и Variation на графике backbone;
- локальный фильтр режима обучения на Performance;
- подсветка различий в сравнении конфигураций (вместо неё переключатель «только различающиеся столбцы»);
- «n=1 → таблица» работает только в `count_chart`.

## TESTING
- `pytest -q tests`: 52 passed (повторный прогон 2026-12-08).
- Реальная таблица (2026-12-07): 2/3/5/5/12 записей, 11 значений Accuracy; источник не изменён.
- Визуально в Chrome, светлая тема: все 6 страниц.
- Не проверено: тёмная тема, шкала LR после правки `dtick`, консоль браузера кроме Gaps, скачивание CSV и Refresh кликом, производительность.
- TDD не соблюдён: тесты и код писались одним пакетом.

## LESSONS LEARNED
- Сначала читать реальные данные: часть идей задания ими не поддерживается.
- Смысловые ошибки ввода (`ReLU` как backbone) автопроверки не ловят.
- Условия эксперимента должны быть столбцами, а не текстом в Notes.

## ОТКРЫТЫЕ ПУНКТЫ
- Данные (`docs/DATA_AUDIT.md`, раздел 5): MT010 0,887 vs 91.6%, `ReLU`, `ReSnNeXt-50`, классы D001, Segmentation у P001, привязка MT009-012 к D003.
- `src/config.py`: пустая переменная окружения перекрывает значение по умолчанию.
- Медленная первая загрузка (более 10 с), причина не выяснялась.
- Репозиторий не инициализирован в git.

## REFERENCES
- `memory-bank/reflection/reflection-ml-survey-dashboard.md`
- `memory-bank/creative/creative-comparison-groups.md`
- `memory-bank/creative/creative-ui-ux.md`
- `docs/DATA_AUDIT.md`, `docs/DASHBOARD_SPECIFICATION.md`, `docs/DATA_DICTIONARY.md`, `README.md`
