# Project: ML Literature Survey — Interactive Analytics Dashboard

## Role

Act as a Senior Python Developer, Data Engineer, and Data Visualization Specialist.

Your task is to design and implement a professional, detailed, interactive analytics dashboard for my ML Literature Survey using Python and Streamlit.

The dashboard must analyze research papers, ML/DL architectures, model configurations, datasets, training methodologies, and experimental performance in the context of drill-core image processing, segmentation, and lithology classification.

You are expected to make technically sound decisions, but you must base all decisions on the actual data and schema rather than assumptions.

---

# 1. Project Context

I am conducting a literature survey of scientific papers published primarily within the last five years.

The research focuses on:

- Machine Learning and Deep Learning approaches.
- Drill-core image processing.
- Lithology classification.
- Image segmentation.
- Feature extraction methods.
- Model architectures and backbones.
- Training configurations and optimization.
- Experimental evaluation and performance metrics.
- Dataset characteristics and annotation methodologies.

The data is maintained in Google Sheets.

IMPORTANT: My tables are intentionally not fully normalized according to conventional relational database design.

Some IDs and other attributes are duplicated across tables for convenience when manually entering and analyzing research data.

Do NOT attempt to normalize, redesign, or restructure my tables.

The dashboard must work with the existing structure.

# 2. First Priority: Inspect the Actual Data

Before writing any application code, inspect the project environment and available Google Sheets MCP tools.

I will provide the Google Sheets URL:

https://docs.google.com/spreadsheets/d/13arjK8GOl3bQJrAnsBzM_qPlNQyN6wJDrJVTFMKzmRQ/edit?gid=1042362928#gid=1042362928

Use the available MCP integration to inspect the spreadsheet directly.

Your first task is to:

1. Identify all spreadsheet tabs.
2. Retrieve their actual column names.
3. Retrieve the available records.
4. Determine the actual data types and formats.
5. Identify ID columns and repeated identifiers.
6. Examine existing relationships between tables.
7. Identify duplicated records, missing values, inconsistent naming, and potential data quality issues.
8. Determine which fields can be used for meaningful analytics.

Do not invent any tables, columns, identifiers, relationships, or metrics.

If a relationship is ambiguous, document the ambiguity instead of guessing.

Pay special attention to duplicated IDs. A repeated Paper_ID or Model_ID does not automatically mean duplicated data.

Distinguish between:
- Intentional denormalization.
- Multiple configurations belonging to one model.
- Multiple models belonging to one paper.
- Multiple experimental results.
- Actual duplicate records.

## Deliverable A: Data Audit

Create a detailed data audit document:

`docs/DATA_AUDIT.md`

It must contain:

- Spreadsheet structure.
- All discovered tables and columns.
- Data types.
- Primary and foreign identifier candidates (without assuming actual constraints).
- Observed relationships.
- Duplicate analysis.
- Missing values.
- Inconsistent categories and naming.
- Potential analytical limitations.
- Recommended aggregation rules.

Include actual examples from the spreadsheet where useful.

Do not modify Google Sheets.

---

# 3. Second Priority: Dashboard Specification

After completing the data audit, design a detailed dashboard specification.

Create:

`docs/DASHBOARD_SPECIFICATION.md`

The specification must describe every proposed page, visualization, KPI, filter, and analytical operation.

For each visualization, specify:

1. Visualization title.
2. Research question it answers.
3. Source spreadsheet and sheet.
4. Actual columns used.
5. Required transformations.
6. Aggregation method.
7. Appropriate chart type.
8. Interactive filters.
9. Potential data quality limitations.

Do not propose visualizations that cannot be supported by the available data.

Prioritize analytical value over the number of charts.

## Proposed dashboard sections

These are initial ideas, not mandatory pages. Adapt them to the actual spreadsheet structure.

### A. Overview

Provide a high-level overview of the literature survey.

Potential KPIs:

- Total number of research papers.
- Total number of distinct models.
- Total number of model configurations.
- Total number of experimental records.
- Number of datasets.
- Number of research tasks.
- Number of publication years covered.

Potential visualizations:

- Publications by year.
- Distribution of research tasks.
- Distribution of ML/DL approaches.
- Most frequently investigated architectures.
- Distribution of publication sources, if available.

### B. Research Papers

Analyze the scientific publications.

Potential analytics:

- Publications over time.
- Publication source distribution.
- Research task distribution.
- Dataset usage across papers.
- Research trends.
- Papers by methodology.

Provide an interactive paper explorer with search and filters.

### C. Model Architecture Analysis

Analyze the models used in the literature.

Potential analytics:

- Architecture frequency.
- CNN vs Transformer vs other architecture families, if classification is supported by the data.
- Backbone frequency.
- Pretrained vs non-pretrained models.
- Model variations.
- Classification vs segmentation model usage.
- Number of classes supported by different approaches.

Create an interactive model comparison table.

Do not confuse an architecture, a backbone, and a model variation.

### D. Training Configuration Analysis

Analyze training configurations.

Potential analytics:

- Optimizer distribution.
- Learning rate distribution.
- Batch size distribution.
- Epoch distribution.
- Loss function frequency.
- Learning rate scheduler usage.
- Weight decay and dropout.
- Data augmentation strategies.
- Hardware distribution.
- Input image dimensions.

Explore relationships between configuration parameters and experimental performance only when the data supports valid comparisons.

### E. Dataset Analysis

Analyze the datasets used in the studies.

Potential analytics:

- Dataset sizes.
- Number of classes.
- Lithology categories.
- Dataset source.
- Image dimensions and resolution.
- Training/validation/test splits.
- Annotation methods.
- Label generation strategies.
- Dataset usage across papers.

### F. Performance Analysis

This is one of the most important sections.

Analyze the experimental performance of different approaches.

Use only metrics actually present in the spreadsheet.

Potential metrics include:

- Accuracy.
- Precision.
- Recall.
- F1-score.
- IoU.
- Dice coefficient.
- Loss.

Potential visualizations:

- Model performance comparison.
- Metric distributions.
- Performance by task.
- Performance by architecture.
- Performance by dataset.
- Performance by training configuration.

CRITICAL:

Never compare values from incompatible evaluation settings.

Before comparing models, examine:
- Dataset identity.
- Task type.
- Class definitions.
- Evaluation split.
- Metric definition.
- Whether the reported value is per-class, macro, micro, weighted, or overall.
- Whether the experiment uses the same evaluation protocol.

Do not average incomparable results.

Clearly distinguish missing metrics from zero-valued metrics.

### G. Research Gaps and Limitations

If the data supports it, identify:

- Underrepresented architectures.
- Underrepresented research tasks.
- Limited dataset diversity.
- Insufficiently investigated lithology classes.
- Lack of standardized evaluation.
- Missing experimental information.
- Underexplored combinations of methodologies.

Distinguish actual observed gaps in the collected literature from assumptions about the entire scientific field.

---

# 4. Data Architecture and Processing

Use the following stack:

- Python 3.12.
- Streamlit.
- Pandas.
- Plotly.
- gspread or an appropriate Google Sheets API integration.
- Google Service Account or another secure authentication method.
- Streamlit caching.

Design a clean architecture.

Suggested structure:

project/
    app.py
    pages/
        overview.py
        papers.py
        models.py
        configurations.py
        datasets.py
        performance.py
        research_gaps.py
    src/
        data/
            google_sheets.py
            loader.py
            validation.py
        analytics/
            papers.py
            models.py
            configurations.py
            datasets.py
            performance.py
        components/
            filters.py
            charts.py
            tables.py
        utils/
            formatting.py
            constants.py
    docs/
        DATA_AUDIT.md
        DASHBOARD_SPECIFICATION.md
        DATA_DICTIONARY.md
    tests/
    .env.example
    .gitignore
    requirements.txt
    README.md

You may adjust the structure if the actual project requires it.

## Data processing requirements

1. Load all required spreadsheet tabs.
2. Keep raw data separate from transformed data.
3. Preserve original identifiers and values.
4. Do not modify the source spreadsheet.
5. Create explicit transformation functions.
6. Handle missing values correctly.
7. Avoid accidental duplicate counting.
8. Validate relationships before joining tables.
9. Avoid many-to-many join multiplication.
10. Document all non-obvious analytical transformations.

IMPORTANT:

Do not assume that every repeated ID represents a unique analytical entity.

For example, distinguish between:
- Number of rows.
- Number of distinct papers.
- Number of distinct models.
- Number of configurations.
- Number of experiments.

These are different quantities.

Create aggregation functions that explicitly define which entity is being counted.

---

# 5. Dashboard Design and UX

The dashboard should look like a professional scientific analytics product rather than a default Streamlit application.

Design requirements:

- Clean and modern interface.
- Professional research-oriented appearance.
- Consistent typography and spacing.
- Responsive layout.
- Light and dark theme compatibility where practical.
- Clear visual hierarchy.
- Interactive Plotly charts.
- Useful tooltips.
- Readable data tables.
- Consistent formatting of metrics.
- Sidebar navigation.
- Global filters where appropriate.
- Section-specific filters.

Use a restrained color palette.

Avoid unnecessary decorative elements, excessive gradients, and meaningless animations.

Use appropriate visualization types:
- Bar charts for categorical comparisons.
- Histograms for distributions.
- Box plots for variability.
- Scatter plots for relationships.
- Heatmaps for multidimensional comparisons.
- Line charts for temporal trends.
- Tables for detailed records.

Every chart must communicate a meaningful research insight.

Do not create charts just to fill space.

---

# 6. Interactivity

Implement meaningful interactions:

- Search by paper title or identifier.
- Filter by publication year.
- Filter by task.
- Filter by architecture.
- Filter by backbone.
- Filter by dataset.
- Filter by training configuration.
- Filter by available metrics.

Only show filters that correspond to actual spreadsheet fields.

Where applicable, support cross-filtering between pages or consistent global filter state.

Allow users to inspect the records behind aggregated visualizations.

Provide downloadable filtered datasets or tables as CSV.

---

# 7. Google Sheets Integration and Security

The application must retrieve data from Google Sheets.

Requirements:

- Store credentials outside source code.
- Use environment variables or Streamlit secrets.
- Add credentials and tokens to `.gitignore`.
- Never expose credentials in logs or UI.
- Implement connection error handling.
- Implement caching with a configurable refresh interval.
- Provide a manual refresh option.
- Display the last successful data refresh time.

The dashboard must be READ-ONLY.

Never update, append, delete, or clear Google Sheets data.

Never change spreadsheet structure.

For the initial implementation, do not introduce a database unless there is a clear technical necessity.

---

# 8. Testing and Validation

Create tests for:

- Google Sheets data loading.
- Column validation.
- Identifier uniqueness assumptions.
- Join behavior.
- Aggregation correctness.
- Duplicate handling.
- Missing values.
- Metric calculations.
- CSV export.

Use sample fixtures based on the actual spreadsheet schema.

Verify that aggregated totals match the underlying data.

Pay special attention to accidental row multiplication after joins.

---

# 9. Development Workflow

Follow this sequence strictly.

PHASE 1 — Discovery:
- Inspect repository.
- Inspect Google Sheets.
- Audit all tables.
- Document findings.

PHASE 2 — Specification:
- Prepare the dashboard specification.
- Identify supported visualizations.
- Define aggregation logic.
- Identify unresolved ambiguities.

PHASE 3 — Approval:
- Present the audit and dashboard specification.
- Wait for my approval before beginning full implementation.

PHASE 4 — Implementation:
- Build the application incrementally.
- Implement data loading first.
- Validate data processing.
- Implement dashboard pages.
- Add filters and interactions.
- Improve visual design.

PHASE 5 — Verification:
- Run tests.
- Check all pages.
- Validate all calculations.
- Check performance.
- Verify that source data remains unchanged.

PHASE 6 — Documentation:
- Provide setup instructions.
- Explain Google Sheets authentication.
- Document environment variables.
- Explain how to run the dashboard.
- Explain how to add new spreadsheet records without modifying application code.

Do not skip phases.

Do not prematurely start implementation before inspecting the real data.

---

# 10. General Rules

1. Never invent schema information.
2. Never assume relationships without evidence.
3. Never modify source Google Sheets.
4. Never normalize my tables.
5. Never silently discard records.
6. Never interpret missing values as zero.
7. Never compare incompatible experimental results.
8. Keep business logic separate from visualization code.
9. Prefer readable and maintainable code over unnecessary abstraction.
10. Explain important architectural decisions.
11. If information is missing, ask me instead of guessing.
12. Maintain a professional scientific research perspective.

## Final Objective

Deliver a comprehensive, interactive, scientifically meaningful ML Literature Survey Dashboard that allows me to explore the collected literature, understand the landscape of ML/DL approaches, compare experimental configurations, investigate model performance, and identify potential research gaps.

The dashboard must be grounded entirely in my actual Google Sheets data.# Project: ML Literature Survey — Interactive Analytics Dashboard

## Role

Act as a Senior Python Developer, Data Engineer, and Data Visualization Specialist.

Your task is to design and implement a professional, detailed, interactive analytics dashboard for my ML Literature Survey using Python and Streamlit.

The dashboard must analyze research papers, ML/DL architectures, model configurations, datasets, training methodologies, and experimental performance in the context of drill-core image processing, segmentation, and lithology classification.

You are expected to make technically sound decisions, but you must base all decisions on the actual data and schema rather than assumptions.

---

# 1. Project Context

I am conducting a literature survey of scientific papers published primarily within the last five years.

The research focuses on:

- Machine Learning and Deep Learning approaches.
- Drill-core image processing.
- Lithology classification.
- Image segmentation.
- Feature extraction methods.
- Model architectures and backbones.
- Training configurations and optimization.
- Experimental evaluation and performance metrics.
- Dataset characteristics and annotation methodologies.

The data is maintained in Google Sheets.

IMPORTANT: My tables are intentionally not fully normalized according to conventional relational database design.

Some IDs and other attributes are duplicated across tables for convenience when manually entering and analyzing research data.

Do NOT attempt to normalize, redesign, or restructure my tables.

The dashboard must work with the existing structure.

# 2. First Priority: Inspect the Actual Data

Before writing any application code, inspect the project environment and available Google Sheets MCP tools.

I will provide the Google Sheets URL:

[INSERT GOOGLE SHEETS URL HERE]

Use the available MCP integration to inspect the spreadsheet directly.

Your first task is to:

1. Identify all spreadsheet tabs.
2. Retrieve their actual column names.
3. Retrieve the available records.
4. Determine the actual data types and formats.
5. Identify ID columns and repeated identifiers.
6. Examine existing relationships between tables.
7. Identify duplicated records, missing values, inconsistent naming, and potential data quality issues.
8. Determine which fields can be used for meaningful analytics.

Do not invent any tables, columns, identifiers, relationships, or metrics.

If a relationship is ambiguous, document the ambiguity instead of guessing.

Pay special attention to duplicated IDs. A repeated Paper_ID or Model_ID does not automatically mean duplicated data.

Distinguish between:
- Intentional denormalization.
- Multiple configurations belonging to one model.
- Multiple models belonging to one paper.
- Multiple experimental results.
- Actual duplicate records.

## Deliverable A: Data Audit

Create a detailed data audit document:

`docs/DATA_AUDIT.md`

It must contain:

- Spreadsheet structure.
- All discovered tables and columns.
- Data types.
- Primary and foreign identifier candidates (without assuming actual constraints).
- Observed relationships.
- Duplicate analysis.
- Missing values.
- Inconsistent categories and naming.
- Potential analytical limitations.
- Recommended aggregation rules.

Include actual examples from the spreadsheet where useful.

Do not modify Google Sheets.

---

# 3. Second Priority: Dashboard Specification

After completing the data audit, design a detailed dashboard specification.

Create:

`docs/DASHBOARD_SPECIFICATION.md`

The specification must describe every proposed page, visualization, KPI, filter, and analytical operation.

For each visualization, specify:

1. Visualization title.
2. Research question it answers.
3. Source spreadsheet and sheet.
4. Actual columns used.
5. Required transformations.
6. Aggregation method.
7. Appropriate chart type.
8. Interactive filters.
9. Potential data quality limitations.

Do not propose visualizations that cannot be supported by the available data.

Prioritize analytical value over the number of charts.

## Proposed dashboard sections

These are initial ideas, not mandatory pages. Adapt them to the actual spreadsheet structure.

### A. Overview

Provide a high-level overview of the literature survey.

Potential KPIs:

- Total number of research papers.
- Total number of distinct models.
- Total number of model configurations.
- Total number of experimental records.
- Number of datasets.
- Number of research tasks.
- Number of publication years covered.

Potential visualizations:

- Publications by year.
- Distribution of research tasks.
- Distribution of ML/DL approaches.
- Most frequently investigated architectures.
- Distribution of publication sources, if available.

### B. Research Papers

Analyze the scientific publications.

Potential analytics:

- Publications over time.
- Publication source distribution.
- Research task distribution.
- Dataset usage across papers.
- Research trends.
- Papers by methodology.

Provide an interactive paper explorer with search and filters.

### C. Model Architecture Analysis

Analyze the models used in the literature.

Potential analytics:

- Architecture frequency.
- CNN vs Transformer vs other architecture families, if classification is supported by the data.
- Backbone frequency.
- Pretrained vs non-pretrained models.
- Model variations.
- Classification vs segmentation model usage.
- Number of classes supported by different approaches.

Create an interactive model comparison table.

Do not confuse an architecture, a backbone, and a model variation.

### D. Training Configuration Analysis

Analyze training configurations.

Potential analytics:

- Optimizer distribution.
- Learning rate distribution.
- Batch size distribution.
- Epoch distribution.
- Loss function frequency.
- Learning rate scheduler usage.
- Weight decay and dropout.
- Data augmentation strategies.
- Hardware distribution.
- Input image dimensions.

Explore relationships between configuration parameters and experimental performance only when the data supports valid comparisons.

### E. Dataset Analysis

Analyze the datasets used in the studies.

Potential analytics:

- Dataset sizes.
- Number of classes.
- Lithology categories.
- Dataset source.
- Image dimensions and resolution.
- Training/validation/test splits.
- Annotation methods.
- Label generation strategies.
- Dataset usage across papers.

### F. Performance Analysis

This is one of the most important sections.

Analyze the experimental performance of different approaches.

Use only metrics actually present in the spreadsheet.

Potential metrics include:

- Accuracy.
- Precision.
- Recall.
- F1-score.
- IoU.
- Dice coefficient.
- Loss.

Potential visualizations:

- Model performance comparison.
- Metric distributions.
- Performance by task.
- Performance by architecture.
- Performance by dataset.
- Performance by training configuration.

CRITICAL:

Never compare values from incompatible evaluation settings.

Before comparing models, examine:
- Dataset identity.
- Task type.
- Class definitions.
- Evaluation split.
- Metric definition.
- Whether the reported value is per-class, macro, micro, weighted, or overall.
- Whether the experiment uses the same evaluation protocol.

Do not average incomparable results.

Clearly distinguish missing metrics from zero-valued metrics.

### G. Research Gaps and Limitations

If the data supports it, identify:

- Underrepresented architectures.
- Underrepresented research tasks.
- Limited dataset diversity.
- Insufficiently investigated lithology classes.
- Lack of standardized evaluation.
- Missing experimental information.
- Underexplored combinations of methodologies.

Distinguish actual observed gaps in the collected literature from assumptions about the entire scientific field.

---

# 4. Data Architecture and Processing

Use the following stack:

- Python 3.12.
- Streamlit.
- Pandas.
- Plotly.
- gspread or an appropriate Google Sheets API integration.
- Google Service Account or another secure authentication method.
- Streamlit caching.

Design a clean architecture.

Suggested structure:

project/
    app.py
    pages/
        overview.py
        papers.py
        models.py
        configurations.py
        datasets.py
        performance.py
        research_gaps.py
    src/
        data/
            google_sheets.py
            loader.py
            validation.py
        analytics/
            papers.py
            models.py
            configurations.py
            datasets.py
            performance.py
        components/
            filters.py
            charts.py
            tables.py
        utils/
            formatting.py
            constants.py
    docs/
        DATA_AUDIT.md
        DASHBOARD_SPECIFICATION.md
        DATA_DICTIONARY.md
    tests/
    .env.example
    .gitignore
    requirements.txt
    README.md

You may adjust the structure if the actual project requires it.

## Data processing requirements

1. Load all required spreadsheet tabs.
2. Keep raw data separate from transformed data.
3. Preserve original identifiers and values.
4. Do not modify the source spreadsheet.
5. Create explicit transformation functions.
6. Handle missing values correctly.
7. Avoid accidental duplicate counting.
8. Validate relationships before joining tables.
9. Avoid many-to-many join multiplication.
10. Document all non-obvious analytical transformations.

IMPORTANT:

Do not assume that every repeated ID represents a unique analytical entity.

For example, distinguish between:
- Number of rows.
- Number of distinct papers.
- Number of distinct models.
- Number of configurations.
- Number of experiments.

These are different quantities.

Create aggregation functions that explicitly define which entity is being counted.

---

# 5. Dashboard Design and UX

The dashboard should look like a professional scientific analytics product rather than a default Streamlit application.

Design requirements:

- Clean and modern interface.
- Professional research-oriented appearance.
- Consistent typography and spacing.
- Responsive layout.
- Light and dark theme compatibility where practical.
- Clear visual hierarchy.
- Interactive Plotly charts.
- Useful tooltips.
- Readable data tables.
- Consistent formatting of metrics.
- Sidebar navigation.
- Global filters where appropriate.
- Section-specific filters.

Use a restrained color palette.

Avoid unnecessary decorative elements, excessive gradients, and meaningless animations.

Use appropriate visualization types:
- Bar charts for categorical comparisons.
- Histograms for distributions.
- Box plots for variability.
- Scatter plots for relationships.
- Heatmaps for multidimensional comparisons.
- Line charts for temporal trends.
- Tables for detailed records.

Every chart must communicate a meaningful research insight.

Do not create charts just to fill space.

---

# 6. Interactivity

Implement meaningful interactions:

- Search by paper title or identifier.
- Filter by publication year.
- Filter by task.
- Filter by architecture.
- Filter by backbone.
- Filter by dataset.
- Filter by training configuration.
- Filter by available metrics.

Only show filters that correspond to actual spreadsheet fields.

Where applicable, support cross-filtering between pages or consistent global filter state.

Allow users to inspect the records behind aggregated visualizations.

Provide downloadable filtered datasets or tables as CSV.

---

# 7. Google Sheets Integration and Security

The application must retrieve data from Google Sheets.

Requirements:

- Store credentials outside source code.
- Use environment variables or Streamlit secrets.
- Add credentials and tokens to `.gitignore`.
- Never expose credentials in logs or UI.
- Implement connection error handling.
- Implement caching with a configurable refresh interval.
- Provide a manual refresh option.
- Display the last successful data refresh time.

The dashboard must be READ-ONLY.

Never update, append, delete, or clear Google Sheets data.

Never change spreadsheet structure.

For the initial implementation, do not introduce a database unless there is a clear technical necessity.

---

# 8. Testing and Validation

Create tests for:

- Google Sheets data loading.
- Column validation.
- Identifier uniqueness assumptions.
- Join behavior.
- Aggregation correctness.
- Duplicate handling.
- Missing values.
- Metric calculations.
- CSV export.

Use sample fixtures based on the actual spreadsheet schema.

Verify that aggregated totals match the underlying data.

Pay special attention to accidental row multiplication after joins.

---

# 9. Development Workflow

Follow this sequence strictly.

PHASE 1 — Discovery:
- Inspect repository.
- Inspect Google Sheets.
- Audit all tables.
- Document findings.

PHASE 2 — Specification:
- Prepare the dashboard specification.
- Identify supported visualizations.
- Define aggregation logic.
- Identify unresolved ambiguities.

PHASE 3 — Approval:
- Present the audit and dashboard specification.
- Wait for my approval before beginning full implementation.

PHASE 4 — Implementation:
- Build the application incrementally.
- Implement data loading first.
- Validate data processing.
- Implement dashboard pages.
- Add filters and interactions.
- Improve visual design.

PHASE 5 — Verification:
- Run tests.
- Check all pages.
- Validate all calculations.
- Check performance.
- Verify that source data remains unchanged.

PHASE 6 — Documentation:
- Provide setup instructions.
- Explain Google Sheets authentication.
- Document environment variables.
- Explain how to run the dashboard.
- Explain how to add new spreadsheet records without modifying application code.

Do not skip phases.

Do not prematurely start implementation before inspecting the real data.

---

# 10. General Rules

1. Never invent schema information.
2. Never assume relationships without evidence.
3. Never modify source Google Sheets.
4. Never normalize my tables.
5. Never silently discard records.
6. Never interpret missing values as zero.
7. Never compare incompatible experimental results.
8. Keep business logic separate from visualization code.
9. Prefer readable and maintainable code over unnecessary abstraction.
10. Explain important architectural decisions.
11. If information is missing, ask me instead of guessing.
12. Maintain a professional scientific research perspective.

## Final Objective

Deliver a comprehensive, interactive, scientifically meaningful ML Literature Survey Dashboard that allows me to explore the collected literature, understand the landscape of ML/DL approaches, compare experimental configurations, investigate model performance, and identify potential research gaps.

The dashboard must be grounded entirely in my actual Google Sheets data.