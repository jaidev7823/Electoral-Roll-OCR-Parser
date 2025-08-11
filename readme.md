# 🗳️ Electoral Data Parser & Analyzer

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.6+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub Issues](https://img.shields.io/github/issues/jaidev7823/Electoral-Roll-OCR-Parser)](https://github.com/jaidev7823/Electoral-Roll-OCR-Parser/issues)
[![GitHub Stars](https://img.shields.io/github/stars/jaidev7823/Electoral-Roll-OCR-Parser)](https://github.com/jaidev7823/Electoral-Roll-OCR-Parser/stargazers)

**Transform messy electoral roll PDFs into clean, searchable databases**

[🚀 Quick Start](#-quick-start) • [📖 Documentation](#-usage) • [🔍 Examples](#-example-queries) • [🤝 Contributing](#-contributing)

</div>

---

## 📋 Overview

A powerful Python tool that converts OCR-processed Indian electoral roll text files into structured SQLite databases. Perfect for researchers, journalists, and civic tech enthusiasts who need to analyze voter data for transparency and accountability.

### ✨ Key Features

- 🔄 **Smart Parsing**: Converts messy OCR text into clean database records
- 🕵️ **Anomaly Detection**: Automatically identifies suspicious patterns and data inconsistencies
- 💬 **Interactive CLI**: User-friendly command-line interface for data exploration
- 📊 **SQL Ready**: Direct SQL query support for advanced analysis
- 🌐 **Multi-language**: Handles English and Marathi text from OCR

---

## 📄 From PDF to Database: The Complete Workflow

Electoral rolls are typically **scanned PDFs** without selectable text. Here's how to extract and process them:

### 🔧 Step 1: Extract Text from PDF (OCR)

#### **Option 1: Google Docs** (Recommended - Free & Easy)
```
1. Upload PDF to Google Drive
2. Right-click → "Open with" → "Google Docs"
3. Google automatically runs OCR
4. Copy all text and save as data.txt
```

#### **Option 2: Tesseract OCR** (Advanced Users)
```bash
# Install Tesseract
sudo apt install tesseract-ocr tesseract-ocr-eng tesseract-ocr-mar

# Convert PDF to images
pdftoppm electoral_roll.pdf page -png

# Run OCR with English + Marathi support
tesseract page-1.png output -l eng+mar

# Combine all outputs into data.txt
```

#### **Option 3: Other Tools**
- 🐍 **PaddleOCR** - Excellent for Indian languages
- 💰 **Adobe Acrobat Pro** - Professional solution
- 💰 **ABBYY FineReader** - High accuracy OCR

### 🔧 Step 2: Parse & Analyze

Once you have the text file, our tool handles the rest!

---

## 🚀 Quick Start

### 1️⃣ Clone & Setup
```bash
git clone https://github.com/jaidev7823/Electoral-Roll-OCR-Parser.git
cd Electoral-Roll-OCR-Parser
pip install -r requirements.txt
```

### 2️⃣ Add Your Data
Place your OCR-extracted text as `data.txt` in the project folder.

### 3️⃣ Parse the Data
```bash
python parse_electoral_data.py
```
✅ Creates `electoral_data.db` with structured voter records

### 4️⃣ Start Exploring
```bash
python query_electoral.py
```
🎯 Interactive CLI for searching and analysis

---

## 📂 Project Structure

```
Electoral-Roll-OCR-Parser/
├── 📄 data.txt                    # Your OCR text input
├── 🗄️ electoral_data.db           # Generated SQLite database
├── 🐍 parse_electoral_data.py     # Main parser script
├── 🔍 query_electoral.py          # Interactive query tool
├── 📋 requirements.txt            # Dependencies
├── 📖 README.md                   # This file
└── 📝 sample_data.txt             # Example data format
```

---

## 🛠 Usage

### 📊 Interactive Analysis Tool

```bash
python query_electoral.py
```

**Available Commands:**
- `suspicious` - 🚨 Show data anomalies and suspicious patterns
- `search <name>` - 🔍 Find voters by name (e.g., `search SHARMA`)
- `age <min> <max>` - 📅 Filter by age range (e.g., `age 18 25`)
- `gender <M/F>` - ⚧ Filter by gender
- `sql <query>` - 💻 Execute custom SQL queries
- `help` - ❓ Show all commands
- `quit` - 🚪 Exit

### 💻 Direct SQL Queries

```bash
# Basic statistics
sqlite3 electoral_data.db "SELECT COUNT(*) FROM voters"

# Search by name
sqlite3 electoral_data.db "SELECT * FROM voters WHERE name LIKE '%YADAV%'"

# Gender distribution
sqlite3 electoral_data.db "SELECT gender, COUNT(*) FROM voters GROUP BY gender"
```

---

## �️ Datoabase Schema

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Primary key (auto-increment) |
| `serial_number` | INTEGER | Voter serial number from roll |
| `name` | TEXT | Full name of voter |
| `father_name` | TEXT | Father's name |
| `husband_name` | TEXT | Husband's name (for married women) |
| `mother_name` | TEXT | Mother's name |
| `house_number` | TEXT | House/address number |
| `age` | INTEGER | Age of voter |
| `gender` | TEXT | Gender (Male/Female) |
| `voter_id` | TEXT | Unique voter ID (e.g., NMW1234567) |
| `photo_available` | TEXT | Photo availability status |
| `constituency_number` | TEXT | Assembly constituency number |
| `constituency_name` | TEXT | Assembly constituency name |
| `section_number` | TEXT | Section number |
| `section_name` | TEXT | Section name |
| `part_number` | TEXT | Part number |

---

## 🔍 Anomaly Detection

Our tool automatically identifies suspicious patterns:

| 🚨 Issue Type | Description | Why It Matters |
|---------------|-------------|----------------|
| **Data Corruption** | Males listed with husband names | Indicates OCR/parsing errors |
| **Duplicate Names** | Same name appears multiple times | Potential duplicate registrations |
| **Overcrowded Addresses** | Too many voters per address | Suspicious voter concentration |
| **Age Anomalies** | Voters below 18 or above 100 | Invalid registrations |
| **Missing Data** | Critical fields empty | Incomplete records |
| **Gender Inconsistencies** | Names don't match listed gender | Data quality issues |

---

## 📊 Example Queries

### 👨‍👩‍👧‍👦 Find Family Members
```sql
SELECT name, age, gender, voter_id 
FROM voters 
WHERE father_name = 'Ramesh Kumar' 
ORDER BY age;
```

### 🔍 Detect Duplicate Registrations
```sql
SELECT name, COUNT(*) as count 
FROM voters 
GROUP BY LOWER(TRIM(name)) 
HAVING COUNT(*) > 1 
ORDER BY count DESC;
```

### 🏠 Identify Overcrowded Addresses
```sql
SELECT house_number, COUNT(*) as voter_count 
FROM voters 
WHERE house_number IS NOT NULL AND house_number != '' 
GROUP BY house_number 
HAVING COUNT(*) > 10 
ORDER BY voter_count DESC;
```

### 📈 Age Distribution Analysis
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

---

## ⚠️ Common Data Quality Issues

Due to OCR processing challenges, you might encounter:

| Issue | Cause | Solution |
|-------|-------|----------|
| **Merged Records** | Multiple voters in one text block | Manual text cleaning |
| **Misaligned Fields** | OCR confusion between columns | Improve OCR quality |
| **Missing Separators** | No clear record boundaries | Add manual separators |
| **Encoding Issues** | Broken Marathi/Devanagari text | Use proper UTF-8 encoding |

---

## 📋 Requirements

- 🐍 **Python 3.6+**
- 🗄️ **SQLite** (included with Python)
- 🔤 **OCR Tool** (Google Docs, Tesseract, etc.)

---

## 🤝 Contributing

We welcome contributions! Here's how you can help:

1. 🍴 Fork the repository
2. 🌿 Create a feature branch (`git checkout -b feature/amazing-feature`)
3. 💾 Commit your changes (`git commit -m 'Add amazing feature'`)
4. 📤 Push to the branch (`git push origin feature/amazing-feature`)
5. 🔄 Open a Pull Request

### 💡 Ideas for Contributions
- 🌐 Support for more Indian languages
- 📊 Data visualization features
- 🔧 Better OCR preprocessing
- 📱 Web interface
- 🧪 More anomaly detection algorithms

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## ⚖️ Legal Disclaimer

This tool is designed for:
- ✅ **Educational purposes**
- ✅ **Transparency research**
- ✅ **Civic engagement**
- ✅ **Data journalism**

**Important:** Only use with publicly available electoral rolls. Comply with local data protection and privacy laws. This tool does NOT reveal voting choices - only publicly available registration data.

---

## 🙏 Acknowledgments

- 🏛️ **Election Commission of India** for maintaining public electoral rolls
- 🔤 **Tesseract OCR** community for excellent OCR tools
- 🐍 **Python community** for amazing libraries
- 👥 **Contributors** who help improve this tool

---

<div align="center">

**Made with ❤️ for transparency and civic engagement**

[⭐ Star this repo](https://github.com/jaidev7823/Electoral-Roll-OCR-Parser) • [🐛 Report Bug](https://github.com/jaidev7823/Electoral-Roll-OCR-Parser/issues) • [💡 Request Feature](https://github.com/jaidev7823/Electoral-Roll-OCR-Parser/issues)

</div>