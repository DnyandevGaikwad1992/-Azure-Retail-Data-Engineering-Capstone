# End-to-End Azure Retail Data Engineering Capstone Project

An end-to-end, low-code cloud data engineering solution built on **Microsoft Azure** implementing the **Medallion Architecture (Bronze, Silver, Gold)** using **Azure Data Factory (ADF)**, **Azure Data Lake Storage Gen2**, **Azure Synapse Analytics**, and **Power BI**.

---

## Architecture Overview

```text
Local Retail Files (Customers, Products, Orders, Payments)
        │
        ▼  [Self-Hosted Integration Runtime + ADF Copy Activity]
ADLS Gen2 — Bronze Layer (Raw Data)
        │
        ▼  [ADF Mapping Data Flows: Cleansing, Deduplication, Type Casting, Assertions]
ADLS Gen2 — Silver Layer (Standardized Parquet)
        │
        ▼  [ADF Mapping Data Flow: Multi-Table Joins, Derived Metrics, Aggregations]
ADLS Gen2 — Gold Layer (Curated Business Parquet)
        │
        ▼  [ADF Bulk Insert Copy Pipeline]
Azure Synapse Analytics — Dedicated SQL Pool (retail_dw)
        │
        ▼  [Import Mode]
Power BI Executive Dashboard
```

---

## Tech Stack & Azure Services

| Service / Tool | Role in Architecture |
| :--- | :--- |
| **Azure Data Factory (ADF)** | Data ingestion, pipeline orchestration, and low-code ETL Mapping Data Flows |
| **Self-Hosted Integration Runtime (SHIR)** | Secure extraction of local source datasets into Azure cloud storage |
| **Azure Data Lake Storage Gen2 (ADLS Gen2)** | Hierarchical storage organized into `bronze`, `silver`, `gold`, and `archive` containers |
| **Azure Synapse Analytics (Dedicated SQL Pool)** | Cloud data warehouse (`retail_dw`) hosting curated Gold reporting tables |
| **Power BI Desktop** | Interactive executive dashboard for revenue, order, category, and state-level KPIs |
| **GitHub & GitHub Actions** | Source control integration for ADF artifacts and automated JSON/pipeline QA validation |

---

## Dataset & Medallion Layers

### 1. Bronze Layer (Raw Ingestion)
Ingests four source datasets (`Customers`, `Products`, `Orders`, and `Payments`) via `PL_Ingest_Local_To_Bronze` into `bronze/` containers without altering raw records.

### 2. Silver Layer (Data Wrangling & Quality Enforcement)
Standardizes raw data into clean **Parquet** files (`silver/`) using four dedicated Mapping Data Flows (`DF_Customer_Transformation`, `DF_Order_Transformation`, `DF_Product_Transformation`, and `DF_Payment_Transformation`):
* **Deduplication & Null Handling:** Removed duplicate primary keys (`CustomerID`, `OrderID`, `ProductID`, `PaymentID`) and filtered invalid null records.
* **Standardization & Type Casting:** Trimmed whitespace, standardized text casing (`UPPER`), cast dates and numeric fields, and enforced business rules (e.g., valid age range `18–100`, positive `Quantity` and `Price`).
* **Data Quality Assertions:** Added `Assert` transformations to enforce `NOT NULL` and domain constraints prior to writing Parquet outputs.

### 3. Gold Layer (Business Aggregations)
`DF_Gold_Transformations` joins `SilverOrders`, `SilverCustomers`, `SilverProducts`, and `SilverPayments`, computes `Total_Amount = Quantity * Price`, and outputs five curated **Parquet** tables into `gold/`:
* `gold/customer_summary/` — Customer-level total orders and total spend
* `gold/product_summary/` — Product-level quantity sold and total revenue
* `gold/monthly_sales/` — Year- and month-wise revenue trends
* `gold/state_sales/` — State-level revenue breakdown (`MH`, `KA`, `DL`)
* `gold/category_sales/` — Product category revenue distribution (`ELECTRONICS`, `CLOTHING`, `FURNITURE`)

### 4. Data Warehousing & BI Dashboard
* **Synapse SQL Load (`PL_Gold_To_Synapse`):** Loads all five Gold Parquet datasets into `retail_dw` tables (`dbo.customer_summary`, `dbo.product_summary`, `dbo.monthly_sales`, `dbo.state_sales`, `dbo.category_sales`).
* **Power BI Dashboard (`Retail_Analytics_Dashboard.pbix`):** Tracks **Total Revenue (297.11K)**, **Total Orders (40)**, category share, monthly sales trends, state-wise sales, and top-performing products.

---

## Repository Structure

```text
├── .github/workflows/       # GitHub Actions CI/CD QA validation workflow
├── dataflow/                # ADF Mapping Data Flow JSON definitions (Silver & Gold)
├── dataset/                 # Linked dataset configurations (Local, Bronze, Silver, Gold, Synapse)
├── factory/                 # Azure Data Factory configuration
├── integrationRuntime/      # Self-Hosted Integration Runtime configuration
├── linkedService/           # ADLS Gen2 and Azure Synapse Linked Services
├── pipeline/                # ADF Orchestration Pipelines
├── tests/                   # Automated validation tests
└── README.md                # Project documentation
```

---

## FinOps & Cost Optimization Best Practices
* **Compute Pausing:** Paused the Azure Synapse Dedicated SQL Pool (`retail_dw`) immediately after loading Gold tables and importing data into Power BI Desktop to eliminate idle compute charges.
* **Columnar Storage:** Stored Silver and Gold layers in compressed **Parquet** format to minimize storage footprint and accelerate query performance.
