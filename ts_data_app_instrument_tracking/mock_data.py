"""Mock data generator for development mode."""
import random
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd


# Mock data constants
INSTRUMENT_TYPES = [
    "Bioreactor",
    "Plate Reader",
    "Cell Counter",
    "Spectrophotometer",
    "HPLC",
    "Mass Spectrometer",
    "PCR Machine",
    "Centrifuge",
]

INSTRUMENT_MODELS = {
    "Bioreactor": ["BioFlo 320", "BIOSTAT B-DCU", "Sartorius BIOSTAT"],
    "Plate Reader": ["SpectraMax M5", "Synergy H1", "CLARIOstar Plus"],
    "Cell Counter": ["Countess II", "Vi-CELL XR", "NucleoCounter NC-200"],
    "Spectrophotometer": ["NanoDrop 2000", "Cary 60", "UV-1800"],
    "HPLC": ["Agilent 1260", "Waters Alliance", "Shimadzu Prominence"],
    "Mass Spectrometer": ["Orbitrap Fusion", "QTRAP 6500", "Xevo TQ-S"],
    "PCR Machine": ["QuantStudio 5", "CFX96", "LightCycler 480"],
    "Centrifuge": ["Sorvall Legend", "Eppendorf 5810R", "Beckman Avanti"],
}

SOURCE_TYPES = ["IDS", "Manual Upload", "API", "FTP", "Email"]

FILE_CATEGORIES = ["raw", "processed", "intermediate", "metadata"]

INSTRUMENT_NAMES = [
    "Lab-A-Bio-01",
    "Lab-A-Bio-02",
    "Lab-B-Reader-01",
    "Lab-B-Reader-02",
    "Lab-C-Counter-01",
    "QC-Spec-01",
    "QC-HPLC-01",
    "Research-MS-01",
    "Research-PCR-01",
    "Production-Centrifuge-01",
]

# Define a fixed set of instruments with consistent identifiers
# This ensures we have realistic unique instrument counts
MOCK_INSTRUMENTS = [
    {
        "type": "Bioreactor",
        "model": "BioFlo 320",
        "name": "Lab-A-Bio-01",
        "serial": "SN-12345",
        "identifier": "ID-BIO-1001",
    },
    {
        "type": "Bioreactor",
        "model": "BIOSTAT B-DCU",
        "name": "Lab-A-Bio-02",
        "serial": "SN-12346",
        "identifier": "ID-BIO-1002",
    },
    {
        "type": "Plate Reader",
        "model": "SpectraMax M5",
        "name": "Lab-B-Reader-01",
        "serial": "SN-23456",
        "identifier": "ID-PLA-2001",
    },
    {
        "type": "Plate Reader",
        "model": "Synergy H1",
        "name": "Lab-B-Reader-02",
        "serial": "SN-23457",
        "identifier": "ID-PLA-2002",
    },
    {
        "type": "Cell Counter",
        "model": "Countess II",
        "name": "Lab-C-Counter-01",
        "serial": "SN-34567",
        "identifier": "ID-CEL-3001",
    },
    {
        "type": "Spectrophotometer",
        "model": "NanoDrop 2000",
        "name": "QC-Spec-01",
        "serial": "SN-45678",
        "identifier": "ID-SPE-4001",
    },
    {
        "type": "HPLC",
        "model": "Agilent 1260",
        "name": "QC-HPLC-01",
        "serial": "SN-56789",
        "identifier": "ID-HPL-5001",
    },
    {
        "type": "Mass Spectrometer",
        "model": "Orbitrap Fusion",
        "name": "Research-MS-01",
        "serial": "SN-67890",
        "identifier": "ID-MAS-6001",
    },
    {
        "type": "PCR Machine",
        "model": "QuantStudio 5",
        "name": "Research-PCR-01",
        "serial": "SN-78901",
        "identifier": "ID-PCR-7001",
    },
    {
        "type": "Centrifuge",
        "model": "Sorvall Legend",
        "name": "Production-Centrifuge-01",
        "serial": "SN-89012",
        "identifier": "ID-CEN-8001",
    },
    {
        "type": "Bioreactor",
        "model": "Sartorius BIOSTAT",
        "name": "Lab-A-Bio-03",
        "serial": "SN-12347",
        "identifier": "ID-BIO-1003",
    },
    {
        "type": "Plate Reader",
        "model": "CLARIOstar Plus",
        "name": "Lab-B-Reader-03",
        "serial": "SN-23458",
        "identifier": "ID-PLA-2003",
    },
    {
        "type": "Cell Counter",
        "model": "Vi-CELL XR",
        "name": "Lab-C-Counter-02",
        "serial": "SN-34568",
        "identifier": "ID-CEL-3002",
    },
    {
        "type": "HPLC",
        "model": "Waters Alliance",
        "name": "QC-HPLC-02",
        "serial": "SN-56790",
        "identifier": "ID-HPL-5002",
    },
    {
        "type": "Mass Spectrometer",
        "model": "QTRAP 6500",
        "name": "Research-MS-02",
        "serial": "SN-67891",
        "identifier": "ID-MAS-6002",
    },
]


def generate_mock_data(
    min_date: Optional[str] = None,
    max_date: Optional[str] = None,
    source_type: Optional[str] = None,
    file_category: Optional[str] = None,
    instrument_type: Optional[str] = None,
    instrument_model: Optional[str] = None,
    instrument_name: Optional[str] = None,
    serial_number: Optional[str] = None,
    identifier: Optional[str] = None,
    num_records: int = 15000,
) -> pd.DataFrame:
    """
    Generate mock instrument tracking data.

    Args:
        min_date: Minimum date for file_created_at (YYYY-MM-DD format)
        max_date: Maximum date for file_created_at (YYYY-MM-DD format)
        source_type: Filter by source type
        file_category: Filter by file category
        instrument_type: Filter by instrument type
        instrument_model: Filter by instrument model
        instrument_name: Filter by instrument name
        serial_number: Filter by serial number
        identifier: Filter by instrument identifier
        num_records: Number of records to generate

    Returns:
        DataFrame with mock instrument tracking data
    """
    # Parse dates
    if min_date:
        start_date = datetime.strptime(min_date, "%Y-%m-%d")
    else:
        start_date = datetime.now() - timedelta(days=90)

    if max_date:
        end_date = datetime.strptime(max_date, "%Y-%m-%d")
    else:
        end_date = datetime.now()

    # Generate random data using fixed instruments
    # For a high-throughput pharma lab, we want realistic file counts
    # Distribute files across instruments with varying activity levels
    records = []
    date_range = (end_date - start_date).days

    # Define activity levels for different instrument types (files per day range)
    activity_levels = {
        "Bioreactor": (50, 150),  # High activity - continuous monitoring
        "Plate Reader": (80, 200),  # Very high activity - multiple assays
        "Cell Counter": (40, 100),  # High activity - frequent cell counts
        "Spectrophotometer": (60, 120),  # High activity - QC measurements
        "HPLC": (100, 250),  # Very high activity - analytical testing
        "Mass Spectrometer": (80, 180),  # High activity - proteomics/metabolomics
        "PCR Machine": (50, 120),  # High activity - molecular biology
        "Centrifuge": (30, 80),  # Moderate activity - sample prep
    }

    # Generate files for each day in the range
    for day_offset in range(max(1, date_range + 1)):
        file_date = start_date + timedelta(days=day_offset)

        # For each instrument, generate a realistic number of files for this day
        for instrument in MOCK_INSTRUMENTS:
            inst_type = instrument["type"]
            inst_model = instrument["model"]
            inst_name = instrument["name"]
            inst_serial = instrument["serial"]
            inst_identifier = instrument["identifier"]

            # Get activity level for this instrument type
            min_files, max_files = activity_levels.get(inst_type, (20, 60))

            # Generate a random number of files for this instrument on this day
            # Add some variability - 20% chance of low activity day
            if random.random() < 0.2:
                num_files_today = random.randint(min_files // 3, min_files)
            else:
                num_files_today = random.randint(min_files, max_files)

            # Generate individual file records
            for _ in range(num_files_today):
                # Generate file info
                src_type = random.choice(SOURCE_TYPES)
                file_cat = random.choice(FILE_CATEGORIES)
                file_id = f"file-{len(records):08d}-{random.randint(1000, 9999)}"
                file_path = f"/data/{inst_type.lower()}/{file_date.strftime('%Y/%m/%d')}/{file_id}.csv"

                record = {
                    "file_id": file_id,
                    "file_path": file_path,
                    "source_type": src_type,
                    "file_category": file_cat,
                    "file_created_at": file_date,
                    "record_created_at": file_date + timedelta(hours=random.randint(0, 24)),
                    "instrument_type": inst_type,
                    "instrument_model": inst_model,
                    "instrument_name": inst_name,
                    "instrument_serial_number": inst_serial,
                    "instrument_identifier": inst_identifier,
                }

                # Add some empty values randomly (5% chance for name, 2% for serial)
                # This simulates real-world data quality issues
                if random.random() < 0.05:
                    record["instrument_name"] = ""
                if random.random() < 0.02:
                    record["instrument_serial_number"] = ""

                records.append(record)

    # Create DataFrame
    df = pd.DataFrame(records)

    # Apply filters
    if source_type:
        df = df[df["source_type"] == source_type]
    if file_category:
        df = df[df["file_category"] == file_category]
    if instrument_type:
        df = df[df["instrument_type"] == instrument_type]
    if instrument_model:
        df = df[df["instrument_model"] == instrument_model]
    if instrument_name:
        df = df[df["instrument_name"] == instrument_name]
    if serial_number:
        df = df[df["instrument_serial_number"] == serial_number]
    if identifier:
        df = df[df["instrument_identifier"] == identifier]

    return df

