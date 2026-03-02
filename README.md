# BottleNeck - Automated Data Pipeline with Kestra

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![DuckDB](https://img.shields.io/badge/DuckDB-SQL-yellow?logo=duckdb)
![Kestra](https://img.shields.io/badge/Kestra-Orchestrator-purple)
![Docker](https://img.shields.io/badge/Docker-Compose-blue?logo=docker)

> An end-to-end automated ETL pipeline for a prestigious wine merchant, orchestrated with Kestra. The pipeline ingests, cleans, merges, and analyzes sales data from two systems (ERP & CMS), computes revenue metrics, and classifies premium wines using statistical methods (z-score).

---

## Table of Contents

- [Business Context](#-business-context)
- [Pipeline Architecture](#-pipeline-architecture)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Pipeline Details](#-pipeline-details)
- [Testing Strategy](#-testing-strategy)
- [Scheduling & Error Handling](#-scheduling--error-handling)
- [Results](#-results)
- [Screenshots](#-screenshots)
- [Lessons Learned](#-lessons-learned)
- [Possible Improvements](#-possible-improvements)

---

## Business Context

BottleNeck is a prestigious wine merchant operating with two separate data systems:

- **ERP** — Internal management system containing product IDs, prices, and stock information (825 products).
- **CMS (Web)** — E-commerce platform containing product listings, titles, and sales data (1,513 raw entries).
- **Liaison file** — A mapping table that bridges `product_id` (ERP) to `sku` (CMS).

The business stakeholders need **monthly automated reports** including:
- Revenue per product and total revenue (Excel report)
- Extraction of **premium wines** (CSV) — for the enterprise client manager
- Extraction of **regular wines** (CSV) — for the retail client manager

Previously, this analysis was performed manually by a Data Analyst. My role as Data Engineer was to **industrialize and automate** the entire process.

---

## Pipeline Architecture

```mermaid
graph TD
    subgraph INPUT["📥 Input Layer"]
        ERP[("🗂 erp.xlsx<br/>825 rows, 5 cols")]
        LIAISON[("🔗 liaison.xlsx<br/>825 rows, 2 cols")]
        WEB[("🌐 web.xlsx<br/>1,513 rows, 28 cols")]
    end

    subgraph CONVERT["⚙️ Format Conversion"]
        T0["T0: Excel → CSV<br/><i>Python / Pandas</i>"]
    end

    subgraph CLEAN["🧹 Cleaning Layer"]
        T1["T1: Clean ERP<br/><i>DuckDB — Deduplication</i><br/>→ 825 rows"]
        TEST1["✅ Test T1<br/>825 rows, 0 duplicates, 0 NULL"]
        T2["T2: Clean WEB<br/><i>DuckDB — Drop NULL + Dedup</i><br/>→ 714 rows"]
        TEST2["✅ Test T2<br/>714 rows, 0 duplicates, 0 NULL"]
    end

    subgraph MERGE["🔀 Merge Layer"]
        T3["T3: Join ERP + Liaison + WEB<br/><i>DuckDB — INNER JOIN</i><br/>→ 714 rows"]
        TEST3["✅ Test T3<br/>714 rows, join coherence"]
    end

    subgraph CALC["📊 Calculation Layer"]
        T4["T4: Revenue Calculation<br/><i>DuckDB — price × total_sales</i><br/>→ Total: €65,652.60"]
        TEST4["✅ Test T4<br/>CA = €65,652.60"]
    end

    subgraph CLASS["🏆 Classification Layer"]
        T5["T5: Z-Score Classification<br/><i>Python / SciPy</i><br/>→ 30 premium, 684 regular"]
        TEST5["✅ Test T5<br/>30 premium wines"]
    end

    subgraph OUTPUT["📤 Output Layer"]
        OUT1["📈 rapport_ca.xlsx<br/><i>Revenue report</i>"]
        OUT2["🥇 vins_premium.csv<br/><i>30 premium wines</i>"]
        OUT3["🍷 vins_ordinaires.csv<br/><i>684 regular wines</i>"]
    end

    ERP --> T0
    LIAISON --> T0
    WEB --> T0
    T0 --> T1
    T0 --> T2
    T1 --> TEST1
    TEST1 --> T3
    T2 --> TEST2
    TEST2 --> T3
    T0 -->|liaison.csv| T3
    T3 --> TEST3
    TEST3 --> T4
    T4 --> TEST4
    TEST4 --> T5
    T5 --> TEST5
    TEST5 --> OUT1
    TEST5 --> OUT2
    TEST5 --> OUT3

    style INPUT fill:#4a90d9,stroke:#333,color:#fff
    style CONVERT fill:#f5a623,stroke:#333,color:#fff
    style CLEAN fill:#7ed321,stroke:#333,color:#fff
    style MERGE fill:#bd10e0,stroke:#333,color:#fff
    style CALC fill:#f8e71c,stroke:#333,color:#000
    style CLASS fill:#d0021b,stroke:#333,color:#fff
    style OUTPUT fill:#722F37,stroke:#333,color:#fff

```


## Tech Stack

| Tool | Role |
|------|------|
| Kestra | Workflow orchestration (YAML-based, Docker-native) |
| DuckDB | In-memory SQL engine for data cleaning, joins, and aggregations |
| Python 3.11 | Excel-to-CSV conversion, z-score classification, report generation |
| Pandas | Data manipulation and Excel I/O |
| SciPy | Statistical z-score computation |
| Docker / Docker Compose | Containerized execution environment |
| PostgreSQL | Kestra metadata backend |


## Project Structure
```bash 
bottleneck-project/
├── data/
│   ├── raw/                          # Source Excel files
│   │   ├── Fichier_erp.xlsx
│   │   ├── fichier_liaison.xlsx
│   │   └── Fichier_web.xlsx
│   └── output/                       # Generated reports
│       ├── rapport_ca.xlsx
│       ├── vins_premium.csv
│       └── vins_ordinaires.csv
├── docs/
│   ├── pipeline_architecture.png     # Architecture diagram
│   └── screenshots/                  # UI screenshots
│       ├── kestra_topology.png
│       ├── kestra_gantt_success.png
│       └── kestra_execution.png
├── kestra/
│   ├── docker-compose.yml            # Official Kestra Docker Compose
│   └── workflow.yml                  # Complete pipeline YAML
├── scripts/
│   ├── explore_data.py               # Data exploration script
│   └── check_ca.py                   # Revenue verification script
├── requirements.txt
├── JOURNALDEBORD.md                  # Project logbook (French)
└── README.md
```

## Getting Started
Prerequisites
```
    Docker & Docker Compose
    Python 3.9+ (for local exploration scripts)
```

1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/bottleneck-pipeline.git
cd bottleneck-pipeline
```

2. Start Kestra
```bash
cd kestra
docker compose up -d
```

Wait ~30 seconds, then open http://localhost:8080.

3. Import the workflow

In the Kestra UI:

    Go to Flows → Create
    Copy-paste the content of kestra/workflow.yml
    Click Save

4. Execute the pipeline

    Click Execute
    Upload the 3 source files from data/raw/
    Monitor execution in the Gantt or Topology view

5. (Optional) Local exploration
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python scripts/explore_data.py
```

## Pipeline Details
T0 — Excel to CSV Conversion

A Python script converts the 3 Excel files to CSV format. This preprocessing step was introduced because the DuckDB instance inside the Kestra container could not download the required extensions (spatial, excel) to read .xlsx files directly. Converting to CSV upfront is a common production pattern that normalizes input formats.
T1 — ERP Cleaning

DuckDB deduplicates the ERP data on product_id using DISTINCT ON. Result: 825 clean rows.
T2 — Web/CMS Cleaning

DuckDB removes rows where sku is NULL or empty, then deduplicates on sku. Result: from 1,513 raw → 1,428 after NULL removal → 714 unique rows.
T3 — Data Fusion

A three-way INNER JOIN through the liaison table: erp_clean.product_id → liaison.product_id → liaison.id_web → web_clean.sku. Result: 714 merged rows.
T4 — Revenue Calculation

Computes chiffre_affaires = price × total_sales for each product. Total revenue: €65,652.60.
T5 — Z-Score Classification

Uses SciPy to compute z-scores on wine prices. A wine is classified as premium if its z-score > 2 (i.e., its price is more than 2 standard deviations above the mean). Result: 30 premium wines, 684 regular wines.

## Testing Strategy

Every processing task is followed by a dedicated validation task:

| Test | Assertions | Method |
|------|------------|--------|
| Test T1 | 825 rows, 0 duplicates on product_id, 0 NULL | DuckDB SQL |
| Test T2 | 714 rows, 0 duplicates on sku, 0 NULL on sku | DuckDB SQL |
| Test T3 | 714 rows, 0 duplicates after join, no NULL in key columns | DuckDB SQL |
| Test T4 | Total revenue = €65,652.60, no NULL revenue, 714 products | DuckDB SQL |
| Test T5 | 30 premium wines, 684 regular wines, total = 714, all premium z-scores > 2, all regular z-scores ≤ 2 | Python |

if any test fails, the pipeline stops immediately to prevent propagating incorrect data downstream.

## Scheduling & Error Handling
Automated Scheduling

The pipeline runs automatically on the 15th of every month at 9:00 AM using a Kestra cron trigger:
```yml 
triggers:
  - id: monthly_schedule
    type: io.kestra.plugin.core.trigger.Schedule
    cron: "0 9 15 * *"
```

Retry Mechanism

Each critical task is configured with automatic retries to handle transient failures (e.g., DuckDB unavailability, Docker image pull issues):
```yml
retry:
  type: constant
  maxAttempt: 3
  interval: PT30S  # 30 seconds between attempts
```
Error Notification

A global error handler logs an alert with the execution ID and timestamp for debugging:
```yml
errors:
  - id: error_notification
    type: io.kestra.plugin.core.log.Log
    message: "ALERT - BottleNeck pipeline failed! Execution: {{ execution.id }}"
```

## Results

| Metric | Value |
|--------|-------|
| Total products (after merge) | 714 |
| Total revenue | €65,652.60 |
| Premium wines (z-score > 2) | 30 |
| Regular wines | 684 |
| Min z-score (premium) | 2.0117 |
| Max z-score (regular) | 1.9541 |
| Pipeline execution time | ~29 seconds |

Output Files

    rapport_ca.xlsx — Two sheets: revenue per product + total revenue summary
    vins_premium.csv — 30 premium wines with z-scores
    vins_ordinaires.csv — 684 regular wines with z-scores

## Screenshots
Pipeline Topology (Kestra UI)

Kestra Topology
Execution Gantt Chart — All Tasks Passed

Kestra Gantt
Pipeline Architecture Diagram

Architecture


## Lessons Learned

DuckDB Extension Issue — The DuckDB instance inside the Kestra Docker container couldn't download extensions (spatial, excel) due to network constraints. The solution was to add a Python preprocessing step (T0) to convert Excel files to CSV, which DuckDB reads natively without any extensions. This turned out to be a more robust production pattern.

Revenue Discrepancy — Our calculated total revenue (€65,652.60) differs from the analyst's original figure (€70,568.60). After double-checking with both DuckDB and pure Python (Pandas), we confirmed our result is consistent and reproducible. 
The difference likely stems from a different calculation methodology.

## Possible Improvements

    Email notifications to stakeholders when reports are generated
    Direct database connections to ERP and CMS instead of Excel file exports
    Interactive dashboard (Metabase, Grafana) for real-time revenue visualization
    Data versioning to track month-over-month trends
    Additional tests: price anomaly detection, data completeness checks
    Namespace-level file storage in Kestra to avoid manual file uploads

📄 License

This project was built as part of a Data Engineer training program.

Built with ❤️  by Behram Korkut
