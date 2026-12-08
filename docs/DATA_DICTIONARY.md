# Data dictionary

Имена — как в таблице. Значения читаются строками. Пропуск: пусто, `Not reported`, `Note reported`, `N/A`, `N\A`.

| Лист | Столбец | Смысл / разбор |
|---|---|---|
| Literature Database | `ID` | ключ статьи (`P001`) |
| | `Year`, `Authors`, `Journal`, `DOI` | метаданные |
| | `Task` | список через запятую |
| | `Dataset` | тип данных, текст |
| Dataset & Annotation | `Datasets_ID` / `Paper_ID` | ключ датасета / статья |
| | `Image count`, `Subsets`, `Number of classes` | целые |
| | `Train/Val/Test/split` | `a/b/c`, сумма 100 |
| | `Dataset name`, `Image resolution`, `Annotation source`, `URL`, `Note`, `Sliced amount` | текст, не парсится |
| Feature Extraction Methods | `Feature_ID` / `Paper_ID` | ключ / статья |
| | `Method`, `Algorithm/Architecture`, `Extracted features`, `Preprocessing`, `Feature selection`, `Notes` | текст |
| Label Generation Methods | `Label_ID` / `Paper_ID` | ключ / статья |
| | `Method`, `Annotation tool/Algorithm`, `Annotation level`, `Annotator`, `Quality control` | текст |
| Model Architecutre | `Model_ID` / `Paper_ID` | ключ / статья |
| | `Model`, `Backbone`, `Model_variation` | разные понятия, не объединяются |
| | `Pretrained` | `TRUE`/`FALSE` |
| | `Task`, `Number of classes`, `Output Type`, `Output activation`, `Notes` | текст |
| Model Configs | `Config_ID` / `Model_ID` | ключ / модель |
| | `LR`, `Batch Size`, `Epochs` | число (дес. запятая допустима); правило вроде `32 +2 every 20 epochs` остаётся текстом |
| | остальные | текст; `Early_Stopping` — `TRUE`/`FALSE` |
| Performance Metrics | `Metric_ID` | ключ результата |
| | `Model_ID`, `Config_ID`, `Dataset_ID` | ссылки |
| | `Model` | подпись модели (денормализация) |
| | `Traning_mode` | режим обучения, часть условий сравнения |
| | `Accuracy`, `Precision`, `Recall`, `F1`, `IoU`, `Dice` | доля 0–1 |
| | `Notes` | комментарий; источник подмножества и сглаживания |
| | `Subset`, `Postprocessing` | необязательные, имеют приоритет над `Notes` |

## Производные значения

| Имя | Определение |
|---|---|
| subset | `Subset`, иначе «first/second/third subset» из Notes, иначе `not specified` |
| postprocessing | `Postprocessing`, иначе `smoothing` по фразе в Notes, иначе `none recorded` |
| группа сравнения | Paper + Dataset_ID + subset + Traning_mode + postprocessing |
| Difference (pp) | semi − fully supervised × 100, только при одной записи с каждой стороны |
