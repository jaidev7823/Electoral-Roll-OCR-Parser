# Electoral Data Parser & Analyzer

A Python tool to parse electoral voter list data from text files (extracted from PDFs) and convert them into a SQLite database for analysis and anomaly detection.

## Features

- **Data Parsing**: Converts unstructured electoral text data into structured SQLite database
- **Anomaly Detection**: Identifies suspicious patterns in voter data
- **Interactive Queries**: Command-line interface for exploring the data
- **SQL Support**: Direct SQL query execution on the electoral database

## Project Structure

```
electoral-data-analyzer/
├── data.txt                    # Raw electoral data (text extracted from PDF)
├── electoral_data.db          # Generated SQLite database
├── parse_electoral_data.py    # Main parser script
├── query_electoral.py         # Interactive query interface
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

## Quick Start

1. Clone the repository:
```bash
git clone <repository-url>
cd electoral-data-analyzer
```

2. Run setup (optional):
```bash
python setup.py
```

3. Add your electoral data as `data.txt` (see `sample_data.txt` for format)

4. Parse the data:
```bash
python parse_electoral_data.py
```

5. Start analyzing:
```bash
python query_electoral.py
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd electoral-data-analyzer
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Step 1: Parse Electoral Data

Place your electoral data text file as `data.txt` in the project directory, then run:

```bash
python parse_electoral_data.py
```

This will:
- Parse the text file and extract voter information
- Create `electoral_data.db` SQLite database
- Display the number of records processed

### Step 2: Analyze Data

#### Option A: Interactive Query Tool
```bash
python query_electoral.py
```

Available commands:
- `suspicious` - Show suspicious patterns
- `search <name>` - Search for voters by name
- `age <min> <max>` - Find voters in age range
- `gender <M/F>` - Find voters by gender
- `sql <query>` - Execute custom SQL query
- `help` - Show help
- `quit` - Exit

#### Option B: Direct SQL Queries
```bash
# Basic statistics
sqlite3 electoral_data.db "SELECT COUNT(*) FROM voters"

# Gender distribution
sqlite3 electoral_data.db "SELECT gender, COUNT(*) FROM voters GROUP BY gender"

# Search by name
sqlite3 electoral_data.db "SELECT * FROM voters WHERE name LIKE '%YADAV%'"

# Find unusual ages
sqlite3 electoral_data.db "SELECT name, age, gender FROM voters WHERE age > 70 OR age < 20"
```

## Database Schema

The SQLite database contains a `voters` table with the following columns:

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key (auto-increment) |
| serial_number | INTEGER | Voter serial number |
| name | TEXT | Voter's full name |
| father_name | TEXT | Father's name |
| husband_name | TEXT | Husband's name (for married women) |
| mother_name | TEXT | Mother's name |
| house_number | TEXT | House/address number |
| age | INTEGER | Voter's age |
| gender | TEXT | Gender (Male/Female) |
| voter_id | TEXT | Unique voter ID (e.g., NMW1234567) |
| photo_available | TEXT | Photo availability status |
| constituency_number | TEXT | Assembly constituency number |
| constituency_name | TEXT | Assembly constituency name |
| section_number | TEXT | Section number |
| section_name | TEXT | Section name |
| part_number | TEXT | Part number |

## Suspicious Patterns Detected

The tool automatically identifies several types of anomalies:

1. **Data Corruption**: Males listed with husband names (should only be for females)
2. **Duplicate Names**: Multiple registrations with identical names
3. **Overcrowded Addresses**: Addresses with unusually high voter counts
4. **Age Anomalies**: Voters below 18 or above 100 years
5. **Missing Information**: Records with missing critical data
6. **Gender Inconsistencies**: Names that don't match the listed gender

## Example Queries

### Find all voters from a specific family
```sql
SELECT name, age, gender, voter_id 
FROM voters 
WHERE father_name = 'Ramesh Kumar' 
ORDER BY age;
```

### Check for potential duplicate registrations
```sql
SELECT name, COUNT(*) as count 
FROM voters 
GROUP BY LOWER(TRIM(name)) 
HAVING COUNT(*) > 1 
ORDER BY count DESC;
```

### Find overcrowded addresses
```sql
SELECT house_number, COUNT(*) as voter_count 
FROM voters 
WHERE house_number IS NOT NULL AND house_number != '' 
GROUP BY house_number 
HAVING COUNT(*) > 10 
ORDER BY voter_count DESC;
```

### Age distribution analysis
```sql
SELECT 
    CASE 
        WHEN age BETWEEN 18 AND 25 THEN '18-25'
        WHEN age BETWEEN 26 AND 35 THEN '26-35'
        WHEN age BETWEEN 36 AND 45 THEN '36-45'
        WHEN age BETWEEN 46 AND 60 THEN '46-60'
        WHEN age > 60 THEN '60+'
        ELSE 'Unknown'
    END as age_group,
    COUNT(*) as count
FROM voters 
GROUP BY age_group
ORDER BY count DESC;
```

## Data Quality Issues

Due to PDF-to-text extraction challenges, some common issues include:

- **Merged Records**: Multiple voter records combined into single entries
- **Field Misalignment**: Data from one field appearing in another
- **Missing Separators**: Lack of clear boundaries between records
- **Encoding Issues**: Special characters not properly converted

## Requirements

- Python 3.6+
- SQLite (included with Python)

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/improvement`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/improvement`)
5. Create a Pull Request

## License

This project is open source and available under the [MIT License](LICENSE).

## Disclaimer

This tool is designed for legitimate electoral data analysis and transparency purposes. Users are responsible for ensuring compliance with local data protection and privacy laws when handling electoral information.

## Support

For issues, questions, or contributions, please open an issue on GitHub or contact the maintainers.
