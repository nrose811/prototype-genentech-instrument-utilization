# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- **Development Mode**: Added support for local development without AWS credentials
  - New `DEVELOPMENT_MODE` environment variable to enable/disable mock data
  - `.env.example` file with configuration template
  - Mock data generator (`mock_data.py`) with realistic instrument tracking data
  - 15 predefined mock instruments across 8 different instrument types
  - Visual warning banner in UI when development mode is active
  - Automatic `.env` file loading via `python-dotenv`
- **Per-Instrument File Tracking**: Enhanced instrument filtering
  - Chart title dynamically updates to show selected instrument from sidebar filter
  - Instrument details card displays type, model, name, and serial number when filtering
  - Supports both weekly (monthly) and daily views for per-instrument data
- **Utilization Insights**: Intelligent analysis of instrument usage patterns
  - Automatically detects trends and anomalies in file upload data
  - Displays insights in an info box at the bottom of the page
  - Insights include: activity levels, idle days, usage spikes, trends, and dominant instrument types
  - Context-aware insights that adapt based on selected instrument filter
  - Helps identify underutilized instruments and unusual activity patterns

### Changed
- Updated `CONTRIBUTING.md` with two setup options:
  - Option 1: Development Mode (recommended for local development)
  - Option 2: Production Mode (AWS Athena)
- Updated `README.md` with local development quick start guide
- Enhanced `input_data.py` to conditionally use mock data when in development mode
- Improved sidebar dropdown population logic to prevent freezing when data loads

### Fixed
- Fixed sidebar filters freezing issue when data is loaded
- Fixed dropdown options not updating after data load
- Ensured consistent instrument identifiers for accurate unique counting
- Fixed duplicate key error when toggling "View By Month" with instrument filter active

### Technical Details
- Mock data includes:
  - 3 Bioreactors (BioFlo 320, BIOSTAT B-DCU, Sartorius BIOSTAT)
  - 3 Plate Readers (SpectraMax M5, Synergy H1, CLARIOstar Plus)
  - 2 Cell Counters (Countess II, Vi-CELL XR)
  - 2 HPLC systems (Agilent 1260, Waters Alliance)
  - 2 Mass Spectrometers (Orbitrap Fusion, QTRAP 6500)
  - 1 PCR Machine (QuantStudio 5)
  - 1 Centrifuge (Sorvall Legend)
  - 1 Spectrophotometer (NanoDrop 2000)
- Each instrument has consistent type, model, name, serial number, and identifier
- Mock data simulates real-world data quality issues (5% missing names, 2% missing serial numbers)
- Supports filtering by instrument type, source type, and file category

## [Previous Versions]

_No previous changelog entries available. This changelog was started on 2026-01-09._

