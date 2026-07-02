# **Master Distance Discrepancy Detection System**

![Status](https://img.shields.io/badge/Status-Completed-green)

![Python Code](https://img.shields.io/badge/Python-Code-blue?logo=python&logoColor=white)
![Sheets API](https://img.shields.io/badge/Google_Sheets-API-34A853?logo=googlesheets&logoColor=white)

A systematic framework to identify and prioritize discrepancies in Master Distance (transportation distance) data. This system provides **Master Distance recommendations** for each store, enabling operations teams to efficiently **prioritize** which Master Distance data should be validated.

## **Problem**

Master Distance represents the round-trip distance between a Hub and a Store. It's **critical** for calculating **delivery costs**.

An inaccurate Master Distance can lead to **significant issues**:
- **Underestimated distances** → Operational problems, driver dissatisfaction
- **Overestimated distances** → Fraud opportunities, inflated costs

With **thousands of stores**, manually validating all Master Distance entries is impractical. The operations team needs to **prioritize** which entries to validate first.

## **Solution**

A rule-based recommendation system applying three methods in priority order:

| Priority | Method | Logic |
|:---:|:---|:---|
| 1 | **Master Distance Method** | Identifies anomalous value based on operational knowledges. Recommendations are filled manually via Google Sheets |
| 2 | **Actual Distance Method** | Uses historical Actual Distance to detect discrepancies via IQR-based outlier filtering and a 3% deviation threshold |
| 3 | **Master Zone Method** | Using delivery zone-based to estimates Master Distance averages from the most frequently visited stores |

If a recommendation is available from a higher-priority method (e.g, Master Distance), the lower-priority methods (e.g, Actual Distance) will be ignored.

## **Result**

Compared to previous result manual approach:

| Metric | Previous Result | Current Result | Improvement |
|:--------|------:|------:|-------------:|
| **Stores Analyzed** | 14.98% | 93.88% | **+78.9% points** |
| **Completion Time** | 90 days | 20 days | **-77.78%** |
| **Future Runtime** | N/A | <3 minutes | **Instant** |

Coverage of 93.88% breaks down as 68.32% stores with recommendations and 25.56% validated stores (confirmed correct, no change needed). The improvement was driven by **three** changes:
 
| Previous Result | Current Result |
|:---|:---|
| **3 months** of historical data | **8 months** of data for more reliable delivery patterns |
| **1 method** (Actual Distance Method only) | **3 complementary methods** covering different store profiles |
| **No** validated store reporting | Separate tracking of **recommended vs. validated stores** |

## **Architecture**
 
```mermaid
flowchart TD
    subgraph Sources["Data Sources"]
        A1["Operational Data\n(8 monthly CSVs)"]
        A2["Master Zone Data\n(1 CSV)"]
        A3["Google Sheets\n(Hub codes, store mappings,\nmanual recommendations)"]
    end
 
    subgraph NB1["01 · Data Preprocessing"]
        B1["Load & Validate\n(null check, dedup)"]
        B2["Standardize Hub Codes\n(name → code via Sheets)"]
        B3["Fix Scientific Notation\nin Store Codes"]
        B4["Inner Join + Filter\nActive Stores Only"]
    end
 
    subgraph NB2["02 · Analysis"]
        direction TB
        C1["1 - Master Distance Method\n(range anomaly check)"]
        C2["2 - Actual Distance Method\n(IQR + deviation filter)"]
        C3["3 - Master Zone Method\n(zone-based average)"]
        C1 -->|"unprocessed stores"| C2
        C2 -->|"unprocessed stores"| C3
    end
 
    subgraph Outputs["Outputs"]
        D1["df_all_data.csv\n(clean merged dataset)"]
        D2["Recommendations\n(Excel per Area Manager,\nzipped into one file)"]
    end
 
    A1 & A2 --> B1
    A3 --> B2 & B3
    B1 --> B2 --> B3 --> B4
    B4 --> D1
    D1 --> NB2
    A3 -->|"manual recommendations"| C1
    NB2 --> D2
```

## **Dataset**

There are three datasets required for this project:

**1. [Operational Data](/data/raw/)**: monthly CSV exports from the delivery system

| Column | Description |
|:---|:---|
| `Delivery Date` | Date when the delivery was performed. |
| `Hub` | Distribution hub responsible for the delivery. |
| `Waybill ID` | Delivery records / Waybill. One `Waybill ID` may contain several `Store Code` |
| `Store Code` | Unique identifier for the destination store. |
| `Actual Distance` | Actual distance traveled (round-trip) for each `Waybill ID` |
| `Master Distance` | Master distance (round-trip) for each `Store Code` |
| `Max Distance` | Maximum `Master Distance` value across all `Store Code` sharing the same `Waybill ID` |

**2. [Master Zone Data](/data/raw/)**: one CSV from the master system

| Column | Description |
|:---|:---|
| `Hub` | Distribution hub responsible for the delivery |
| `Customer Code` | Unique identifier for customer |
| `Customer Name` | Name of customer |
| `Store Code` | Unique identifier for the destination store |
| `Master Distance` | Master distance (round-trip) for each `Store Code` |
| `Zone code` | Zone identifier used to group nearby stores with similar delivery costs |
| `District`, `City`, `Province` | Geographic info |
| `Store Status` | Store active status (1=active, 0=inactive) |

**3. [Google Sheets](https://docs.google.com/spreadsheets/d/1MVS6P-soiEP4A9l3wHpl2PkINO1yE-q9oSSqZs34XfE/edit?usp=sharing)**: accessed via Service Account API
 
Three worksheets are required in a single spreadsheet:
 
| Worksheet | Purpose | Key Columns |
|:---|:---|:---|
| `Master Hub` | Maps Hub names to Hub codes and gives Area Manager name | `Hub Name`, `Hub Code`, `Area Manager` |
| `Scientific Store Code Mapping` | Maps scientific-notation store codes to correct codes | `Hub Code`, `Master Distance`, `Scientific Store Code`, `Corrected Store Code` |
| `Master Distance Manual Recommendations` | Manually filled recommendations for Master Distance Method | `Hub`, `Zone Code`, `Store Code`, `Master Distance`, `Master Distance Recommendation` |

## **Repo Structure**
```
master-distance-discrepancy-detection-system/
├── src/
│   ├── __init__.py
│   ├── config.py               # Centralized configuration and constants
│   ├── google_sheets_io.py     # Google Sheets API read/write integration
│   ├── data_preprocessing.py   # Hub code standardization, scientific notation correction
│   └── utils.py                # Logging, IQR filtering, DataTracker, visualization
├── notebooks/
│   ├── 01-Data-Preprocessing.ipynb   # Cleans and merges Operational + Master Zone data
│   └── 02-Analysis.ipynb             # Runs three recommendation methods, saves results
├── data/
│   ├── raw/                    # Input CSV files (dummy included)
│   ├── clean/                  # Preprocessed merged dataset (not included)
│   └── done/                   # Final recommendation Excel files (not included)
├── logs/                       # Execution logs (not included)
├── requirements.txt
├── .env                        # Environment variables (not included, copy from .env.example)
├── credentials.json            # Google Service Account key (not included)
└── README.md
```

## **Author**

**Muhammad Naufal At-Thoriq**
- GitHub: [MNAtthoriq](https://github.com/MNAtthoriq)
- LinkedIn: [Muhammad Naufal At-Thoriq](https://linkedin.com/in/mnatthoriq)
