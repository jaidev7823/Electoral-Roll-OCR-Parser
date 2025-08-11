import sqlite3

def connect_db():
    return sqlite3.connect('electoral_data.db')

def basic_stats():
    conn = connect_db()
    cursor = conn.cursor()
    
    print("=== BASIC ELECTORAL DATA STATISTICS ===\n")
    
    # Total voters
    cursor.execute("SELECT COUNT(*) FROM voters")
    total = cursor.fetchone()[0]
    print(f"Total Voters: {total}")
    
    # Gender distribution
    cursor.execute("SELECT gender, COUNT(*) FROM voters GROUP BY gender")
    print("\nGender Distribution:")
    for gender, count in cursor.fetchall():
        print(f"  {gender}: {count}")
    
    # Age statistics
    cursor.execute("SELECT MIN(age), MAX(age), AVG(age) FROM voters WHERE age IS NOT NULL")
    min_age, max_age, avg_age = cursor.fetchone()
    print(f"\nAge Statistics:")
    print(f"  Minimum Age: {min_age}")
    print(f"  Maximum Age: {max_age}")
    print(f"  Average Age: {avg_age:.1f}")
    
    conn.close()

def find_suspicious():
    conn = connect_db()
    cursor = conn.cursor()
    
    print("\n=== SUSPICIOUS PATTERNS ===\n")
    
    # Duplicate names
    cursor.execute("""
        SELECT name, COUNT(*) as count 
        FROM voters 
        GROUP BY LOWER(TRIM(name)) 
        HAVING COUNT(*) > 1 
        ORDER BY count DESC
        LIMIT 10
    """)
    
    duplicates = cursor.fetchall()
    if duplicates:
        print("1. DUPLICATE NAMES:")
        for name, count in duplicates:
            print(f"   '{name}' appears {count} times")
    
    # Overcrowded addresses
    cursor.execute("""
        SELECT house_number, COUNT(*) as count 
        FROM voters 
        WHERE house_number IS NOT NULL AND house_number != '' 
        GROUP BY house_number 
        HAVING COUNT(*) > 8 
        ORDER BY count DESC
        LIMIT 10
    """)
    
    crowded = cursor.fetchall()
    if crowded:
        print("\n2. OVERCROWDED ADDRESSES (>8 voters):")
        for address, count in crowded:
            print(f"   '{address}': {count} voters")
    
    # Unusual ages
    cursor.execute("""
        SELECT name, age, gender, voter_id 
        FROM voters 
        WHERE age < 18 OR age > 100
        ORDER BY age
    """)
    
    unusual_ages = cursor.fetchall()
    if unusual_ages:
        print("\n3. UNUSUAL AGES (Below 18 or above 100):")
        for name, age, gender, voter_id in unusual_ages:
            print(f"   {name} - Age: {age}, Gender: {gender}, ID: {voter_id}")
    
    # Missing information
    cursor.execute("""
        SELECT 
            SUM(CASE WHEN name IS NULL OR name = '' THEN 1 ELSE 0 END) as missing_names,
            SUM(CASE WHEN age IS NULL THEN 1 ELSE 0 END) as missing_ages,
            SUM(CASE WHEN gender IS NULL OR gender = '' THEN 1 ELSE 0 END) as missing_gender,
            SUM(CASE WHEN voter_id IS NULL OR voter_id = '' THEN 1 ELSE 0 END) as missing_voter_id
        FROM voters
    """)
    
    missing = cursor.fetchone()
    print("\n4. MISSING INFORMATION:")
    print(f"   Missing Names: {missing[0]}")
    print(f"   Missing Ages: {missing[1]}")
    print(f"   Missing Gender: {missing[2]}")
    print(f"   Missing Voter IDs: {missing[3]}")
    
    conn.close()

def search_voter(search_term):
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT name, age, gender, father_name, husband_name, house_number, voter_id
        FROM voters 
        WHERE LOWER(name) LIKE LOWER(?) 
           OR LOWER(COALESCE(father_name, '')) LIKE LOWER(?) 
           OR LOWER(COALESCE(husband_name, '')) LIKE LOWER(?)
           OR voter_id LIKE ?
        ORDER BY name
    """, [f"%{search_term}%"] * 4)
    
    results = cursor.fetchall()
    if results:
        print(f"\n=== SEARCH RESULTS FOR '{search_term}' ===")
        for row in results:
            name, age, gender, father, husband, address, voter_id = row
            print(f"Name: {name}")
            print(f"  Age: {age}, Gender: {gender}")
            print(f"  Father: {father}")
            print(f"  Husband: {husband}")
            print(f"  Address: {address}")
            print(f"  Voter ID: {voter_id}")
            print()
    else:
        print(f"No results found for '{search_term}'")
    
    conn.close()

if __name__ == "__main__":
    basic_stats()
    find_suspicious()
    
    print("\n=== INTERACTIVE SEARCH ===")
    print("Enter search terms (name, voter ID, etc.) or 'quit' to exit:")
    
    while True:
        try:
            search_term = input("\nSearch: ").strip()
            if search_term.lower() == 'quit':
                break
            if search_term:
                search_voter(search_term)
        except KeyboardInterrupt:
            print("\nExiting...")
            break