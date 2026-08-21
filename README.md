# NIST GFAgie01 Smart Manufacturing Analytics

## Overview

A Python-based smart manufacturing analytics project using telemetry from the **NIST Smart Manufacturing Test Bed**, focused on the **GFAgie01** manufacturing asset.

The project investigates how machine events and time-series signals can be transformed into operational intelligence for understanding **faults, availability losses, precursor conditions, early warnings, and predictive alerts**.

The workflow combines **Python-based data engineering**, **Apache Spark and Databricks** for scalable data processing and analytics, statistical and time-series analysis, and **Tableau for visualization**.

## Research Focus

The project examines:

- Machine events and operating states
- Fault occurrence, recurrence, and progression
- Machine-state transitions
- Availability losses and recovery
- Precursor signals preceding availability loss
- Early-warning patterns
- Predictive discrimination
- Predictive alert validation
- Temporal out-of-sample validation

## Analytical Pipeline

Raw Telemetry
    ->
Data Profiling and Machine Timeline
    ->
Event and Fault Analysis
    ->
Machine State and Statistical Analysis
    ->
Availability and Loss Analysis
    ->
Precursor and Early-Warning Analysis
    ->
Predictive Alert Validation
    ->
Temporal Out-of-Sample Validation
    ->
Final Tableau Datasets
    ->
Tableau Visualization

The project contains **41 analytical stages**, progressing from raw telemetry profiling to predictive validation and final visualization.

## Project Structure

NIST_GFAgie01_Smart_Manufacturing_Analytics/
|
|-- 01-41 Analytical Python Scripts
|-- 03_Analysis_Data/
|-- 04_Final_Datasets/
|-- Tableau/
|-- GFAgie01 Smart Manufacturing Analytics.twb
`-- GFAgie01 Smart Manufacturing Analytics.twbx

## Technology Stack

**Analysis:** Python, pandas, NumPy, Apache Spark, Databricks, statistical and time-series analysis

**Visualization:** Tableau

**Version Control:** Git and GitHub

**Data Source:** NIST Smart Manufacturing Test Bed / MTConnect telemetry

## Research Contribution

The project demonstrates a progression from **machine telemetry to operational intelligence**:

Telemetry -> Data Engineering -> Statistical Analysis
-> Fault and Availability Analysis -> Precursor Detection
-> Early Warning -> Predictive Validation -> Visualization

This approach demonstrates how industrial time-series data can be analysed to investigate machine reliability, operational risk, availability loss, and potential predictive-maintenance applications.

## Project Status

**Analytical pipeline completed and consolidated for visualization.**

The project includes the analytical scripts, derived datasets, predictive validation outputs, Tableau artifacts, and Git version history.

## Author

**Blessing Taurai Chikowore**

Business & Systems Analyst | Data Analytics | Smart Manufacturing Analytics

## Data Source

This project uses data from the **NIST Smart Manufacturing Systems (SMS) Test Bed**.

**Original NIST repository:**

https://github.com/usnistgov/smstestbed

**Analytical project repository:**

https://github.com/bhuleb12-code/NIST_GFAgie01_Smart_Manufacturing_Analytics
