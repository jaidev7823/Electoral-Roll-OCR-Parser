import sqlite3
import re
from typing import Dict, List, Optional

def create_database():
    """Create SQLite database and table for electoral data"""
    conn = sqlite3.connect('electoral_data.db')
    cursor = conn.cursor()
    
    # Create table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS voters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            serial_number INTEGER,
            name TEXT,
            father_name TEXT,
            husband_name TEXT,
            mother_name TEXT,
            house_number TEXT,
            age INTEGER,
            gender TEXT,
            voter_id TEXT,
            photo_available TEXT,
            constituency_number TEXT,
            constituency_name TEXT,
            section_number TEXT,
            section_name TEXT,
            part_number TEXT
        )
    ''')
    
    conn.commit()
    return conn

def parse_voter_record(text_block: str, constituency_info: Dict) -> Optional[Dict]:
    """Parse a single voter record from text block"""
    voter = {}
    
    # Extract serial number (first number in the block)
    serial_match = re.search(r'^(\d+)', text_block.strip())
    if serial_match:
        voter['serial_number'] = int(serial_match.group(1))
    
    # Extract voter ID (pattern like NMW1234567)
    voter_id_match = re.search(r'([A-Z]{3}\d{7})', text_block)
    if voter_id_match:
        voter['voter_id'] = voter_id_match.group(1)
    
    # Extract name
    name_match = re.search(r'Name\s*:\s*([^\n]+)', text_block, re.IGNORECASE)
    if name_match:
        voter['name'] = name_match.group(1).strip()
    
    # Extract father's name
    father_match = re.search(r"Father's Name\s*:\s*([^\n]+)", text_block, re.IGNORECASE)
    if father_match:
        voter['father_name'] = father_match.group(1).strip()
    
    # Extract husband's name
    husband_match = re.search(r"Husband's Name\s*:\s*([^\n]+)", text_block, re.IGNORECASE)
    if husband_match:
        voter['husband_name'] = husband_match.group(1).strip()
    
    # Extract mother's name
    mother_match = re.search(r"Mother's Name\s*:\s*([^\n]+)", text_block, re.IGNORECASE)
    if mother_match:
        voter['mother_name'] = mother_match.group(1).strip()
    
    # Extract house number
    house_match = re.search(r'House Number\s*:\s*([^\n]*)', text_block, re.IGNORECASE)
    if house_match:
        voter['house_number'] = house_match.group(1).strip()
    
    # Extract age
    age_match = re.search(r'Age\s*:\s*(\d+)', text_block, re.IGNORECASE)
    if age_match:
        voter['age'] = int(age_match.group(1))
    
    # Extract gender
    gender_match = re.search(r'Gender\s*:\s*(\w+)', text_block, re.IGNORECASE)
    if gender_match:
        voter['gender'] = gender_match.group(1).strip()
    
    # Extract photo availability
    photo_match = re.search(r'Photo\s*\n\s*(Available|Not Available)', text_block, re.IGNORECASE)
    if photo_match:
        voter['photo_available'] = photo_match.group(1).strip()
    
    # Extract part number
    part_match = re.search(r'Part No\.\s*:\s*(\d+)', text_block, re.IGNORECASE)
    if part_match:
        voter['part_number'] = part_match.group(1).strip()
    
    # Add constituency information
    voter.update(constituency_info)
    
    return voter if voter.get('name') else None

def parse_electoral_data(filename: str):
    """Parse the entire electoral data file"""
    conn = create_database()
    cursor = conn.cursor()
    
    with open(filename, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Extract constituency and section information
    constituency_match = re.search(r'Assembly Constituency No and Name\s*:\s*(\d+)-([^\n]+)', content)
    section_match = re.search(r'Section No and Name\s*:\s*(\d+)-([^\n]+)', content)
    
    constituency_info = {}
    if constituency_match:
        constituency_info['constituency_number'] = constituency_match.group(1).strip()
        constituency_info['constituency_name'] = constituency_match.group(2).strip()
    
    if section_match:
        constituency_info['section_number'] = section_match.group(1).strip()
        constituency_info['section_name'] = section_match.group(2).strip()
    
    # Split content into individual voter records
    # Look for patterns that start with a number followed by voter ID
    voter_blocks = re.split(r'\n(?=\d+\s*\n?[A-Z]{3}\d{7})', content)
    
    voters_inserted = 0
    
    for block in voter_blocks:
        if not block.strip():
            continue
            
        voter = parse_voter_record(block, constituency_info)
        if voter:
            # Insert into database
            cursor.execute('''
                INSERT INTO voters (
                    serial_number, name, father_name, husband_name, mother_name,
                    house_number, age, gender, voter_id, photo_available,
                    constituency_number, constituency_name, section_number,
                    section_name, part_number
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                voter.get('serial_number'),
                voter.get('name'),
                voter.get('father_name'),
                voter.get('husband_name'),
                voter.get('mother_name'),
                voter.get('house_number'),
                voter.get('age'),
                voter.get('gender'),
                voter.get('voter_id'),
                voter.get('photo_available'),
                voter.get('constituency_number'),
                voter.get('constituency_name'),
                voter.get('section_number'),
                voter.get('section_name'),
                voter.get('part_number')
            ))
            voters_inserted += 1
    
    conn.commit()
    conn.close()
    
    print(f"Successfully parsed and inserted {voters_inserted} voter records into electoral_data.db")
    return voters_inserted

if __name__ == "__main__":
    parse_electoral_data('data.txt')