# Аудит данных: TanquarAI_Survey

Прочитано 2026-12-07 через service account, только чтение. Это снимок: таблица пополняется.

## 1. Структура

| Лист (gid) | Записей | Пустых шаблонных строк | Ключ-кандидат | Ссылки |
|---|---|---|---|---|
| Literature Database (0) | 2 | 0 | ID | — |
| Dataset & Annotation (1209637195) | 3 | 0 | Datasets_ID | Paper_ID |
| Feature Extraction Methods (168629055) | 1 | 0 | Feature_ID | Paper_ID |
| Label Generation Methods (1204261691) | 1 | 0 | Label_ID | Paper_ID |
| Model Architecutre (1042362928) | 5 | 9 | Model_ID | Paper_ID |
| Model Configs (1291532879) | 5 | 9 | Config_ID | Model_ID |
| Performance Metrics (855707177) | 12 | 0 | Metric_ID | Model_ID, Config_ID, Dataset_ID |

Названия листов и столбцов приведены как есть, включая опечатки (`Architecutre`, `Traning_mode`). Код должен использовать именно их.

Пустые шаблонные строки содержат только `FALSE` (чекбоксы `Pretrained`, `Early_Stopping`). Это не записи: без фильтра счётчик моделей будет 14 вместо 5, а доля непредобученных — ложной.

## 2. Столбцы и типы

Пропуски: B = пустая ячейка, NR = `Not reported` / `N/A` / `N\A` / `Note reported`.

| Лист | Столбцы (тип) | Пропуски |
|---|---|---|
| Literature | ID, Year (int), Authors, Journal, DOI (URL), Task (список через `,`), Dataset (текст) | нет |
| Datasets | Paper_ID, Datasets_ID, Dataset name, Image count (int), Subsets (int), Image resolution, Number of classes (int), Annotation source, Train/Val/Test/split (`a/b/c`), URL, Note, Sliced amount (свободный текст) | resolution NR 3/3; name NR 1; URL NR 2; Sliced NR 1 |
| Features | Feature_ID, Paper_ID, Method, Algorithm/Architecture (список `;`), Extracted features (список `;`), Preprocessing, Feature selection, Notes | `N\A` в Feature selection |
| Labels | Label_ID, Paper_ID, Method, Annotation tool/Algorithm, Annotation level, Annotator, Quality control | нет |
| Models | Model_ID, Paper_ID, Model, Backbone, Pretrained (bool), Task, Number of classes (`4` или `5; 4`), Output Type, Model_variation, Output activation, Notes | Output Type B 3/5 |
| Configs | Config_ID, Model_ID, Optimizer, LR (дес. запятая), Batch Size (int или правило), Epochs (int), Loss Function, Scheduler, Weight_Decay, Dropout (дес. точка), Activation, Augmentation (текст), Hardware, input_size, Early_Stopping (bool), Early_Stopping_Patience, Early_Stopping_Monitor, Weight_Restoration | Scheduler, Weight_Decay NR 5/5; Dropout, Activation, ES-поля NR 3/5; Augmentation B 3; Optimizer, Hardware NR 2; Loss NR 1 |
| Metrics | Metric_ID, Model_ID, Config_ID, Dataset_ID, Model, Traning_mode, Accuracy (доля, дес. запятая), Precision, Recall, F1, IoU, Dice, Notes | Accuracy B 1/12 (MT009); Precision, Recall, F1, IoU, Dice — NR 12/12 |

## 3. Связи (наблюдаемые, не гарантированные)

```
Paper 1─N Dataset | Feature | Label | Model
Model 1─1 Config            (сейчас; допускать 1─N)
Metric N─1 Model, Config, Dataset
```

Висячих ссылок нет. Config_ID в метриках всегда соответствует своей Model_ID. Feature и Label есть только у P001.

## 4. Дубликаты

Полных дубликатов нет, ID уникальны. Повторы тройки (Model, Config, Dataset) в метриках — это разные эксперименты:
- P001: различаются `Traning_mode` и подмножеством («First/Second subset» **только в Notes**);
- MT010 и MT012: различаются постобработкой (сглаживание), тоже только в Notes.

`Metrics.Model` и `Models.Paper_ID` — намеренная денормализация.

## 5. Несогласованности — прошу проверить в таблице

| # | Где | Что |
|---|---|---|
| 1 | M001 Backbone = `ReLU` | это функция активации, не backbone |
| 2 | M004 Backbone `ReSnNeXt-50`, в метриках `ResNeXt-50` | опечатка разделит категорию |
| 3 | `Model`: `CNN` / `CNN VGG16`; в метриках `CNN` / `VGG16` / `ResNet-18` | разный смысл столбца в двух листах |
| 4 | D001: 8 классов; модели P001: `5; 4` (сумма 9) | общий класс или ошибка? |
| 5 | MT009–MT012 ссылаются на D003 (12 изображений, 0/0/100, 5 классов; модели на 4) | D003 или тестовая часть D002? |
| 6 | MT010 Accuracy 0,887, а в заметке «91.6% accuracy calculated for the new borehole core only» | какое число относится к D003? Аналогично MT011 (0,791 / 89.6%) |
| 7 | D002 не имеет ни одной метрики | следствие п.5? |
| 8 | `Sliced amount`: `96,983` (запятая-разделитель тысяч) и `75.500` (точка) | как число не парсить |
| 9 | Batch Size `32 +2 every 20 epochs`; input_size в 4 написаниях | нужен разбор с сохранением оригинала |
| 10 | `at el.`, `Scince and Enginerring`, `NVDIA`, `Note reported`, `exceptet` | опечатки |
| 11 | P001 Task включает Segmentation, но все 5 моделей — Classification | сегментация не внесена или это этап предобработки? |

## 6. Аналитические ограничения

- **2 статьи.** Тренды, распределения и «пробелы в науке» статистически невозможны; можно только описывать собранный корпус.
- Единственная числовая метрика — Accuracy, её тип (overall/macro, val/test) не указан.
- Нет названий статей, названий литологических классов, семейства архитектуры, времени обучения.
- Сравнимость задаётся частично свободным текстом Notes.
- Между статьями accuracy несопоставима: разные датасеты и классы.

## 7. Правила агрегации

1. Строки без значений (кроме `FALSE`) — шаблонные, исключаются. Частично заполненные строки без ключа не удалять молча, а показывать в «качестве данных».
2. Считать `nunique` по ID своей сущности: статьи, датасеты, модели, конфигурации, записи метрик — разные числа.
3. Соединять только от «многих» к «одному» (`validate="many_to_one"`); число строк метрик после join неизменно.
4. Пропуск = `NaN` с причиной (blank / not reported), никогда не 0. `FALSE` в записи — настоящее значение.
5. Не усреднять метрики. Сравнивать только внутри группы: Paper + Dataset + подмножество + Traning_mode + постобработка.
6. Исходные строки хранить, разобранные значения — в отдельных столбцах.
