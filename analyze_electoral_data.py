import sqlite3
import pandas as pd
from collections import Counter

def connect_db():
    """Connect to the electoral database"""
    return sqlite3.connect('electoral_data.db')

def basic_stats():
    """Show basic statistics about the electoral data"""
    conn = connect_db()
    
    print("=== BASIC ELECTORAL DATA STATISTICS ===\n")
    
    # Total voters
    total_voters = pd.read_sql_query("SELECT COUNT(*) as count FROM voters", conn)
    print(f"Total Voters: {total_voters['count'].iloc[0]}")
    
    # Gender distribution
    gender_dist = pd.read_sql_query("SELECT gender, COUNT(*) as count FROM voters GROUP BY gender", conn)
    print("\nGender Distribution:")
    for _, row in gender_dist.iterrows():
        print(f"  {row['gender']}: {row['count']}")
    
    # Age distribution
    age_stats = pd.read_sql_query("SELECT MIN(age) as min_age, MAX(age) as max_age, AVG(age) as avg_age FROM voters WHERE age IS NOT NULL", conn)
    print(f"\nAge Statistics:")
    print(f"  Minimum Age: {age_stats['min_age'].iloc[0]}")
    print(f"  Maximum Age: {age_stats['max_age'].iloc[0]}")
    print(f"  Average Age: {age_stats['avg_age'].iloc[0]:.1f}")
    
    # Age groups
    age_groups = pd.read_sql_query("""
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
        ORDER BY count DESC
    """, conn)
    
    print("\nAge Group Distribution:")
    for _, row in age_groups.iterrows():
        print(f"  {row['age_group']}: {row['count']}")
    
    conn.close()

def find_suspicious_patterns():
    """Find potentially suspicious patterns in the data"""
    conn = connect_db()
    
    print("\n=== SUSPICIOUS PATTERNS ANALYSIS ===\n")
    
    # 1. Duplicate names
    duplicates = pd.read_sql_query("""
        SELECT name, COUNT(*) as count 
        FROM voters 
        GROUP BY LOWER(TRIM(name)) 
        HAVING COUNT(*) > 1 
        ORDER BY count DESC
    """, conn)
    
    if not duplicates.empty:
        print("1. DUPLICATE NAMES (Potential duplicate registrations):")
        for _, row in duplicates.head(10).iterrows():
            print(f"   '{row['name']}' appears {row['count']} times")
        print()
    
    # 2. Same house number with many voters
    crowded_houses = pd.read_sql_query("""
        SELECT house_number, COUNT(*) as count 
        FROM voters 
        WHERE house_number IS NOT NULL AND house_number != '' 
        GROUP BY house_number 
        HAVING COUNT(*) > 10 
        ORDER BY count DESC
    """, conn)
    
    if not crowded_houses.empty:
        print("2. OVERCROWDED ADDRESSES (More than 10 voters per address):")
        for _, row in crowded_houses.head(10).iterrows():
            print(f"   Address '{row['house_number']}': {row['count']} voters")
        print()
    
    # 3. Unusual age patterns
    unusual_ages = pd.read_sql_query("""
        SELECT name, age, gender, voter_id 
        FROM voters 
        WHERE age < 18 OR age > 100
        ORDER BY age
    """, conn)
    
    if not unusual_ages.empty:
        print("3. UNUSUAL AGES (Below 18 or above 100):")
        for _, row in unusual_ages.iterrows():
            print(f"   {row['name']} - Age: {row['age']}, Gender: {row['gender']}, ID: {row['voter_id']}")
        print()
    
    # 4. Missing critical information
    missing_info = pd.read_sql_query("""
        SELECT 
            SUM(CASE WHEN name IS NULL OR name = '' THEN 1 ELSE 0 END) as missing_names,
            SUM(CASE WHEN age IS NULL THEN 1 ELSE 0 END) as missing_ages,
            SUM(CASE WHEN gender IS NULL OR gender = '' THEN 1 ELSE 0 END) as missing_gender,
            SUM(CASE WHEN voter_id IS NULL OR voter_id = '' THEN 1 ELSE 0 END) as missing_voter_id
        FROM voters
    """, conn)
    
    print("4. MISSING CRITICAL INFORMATION:")
    row = missing_info.iloc[0]
    print(f"   Missing Names: {row['missing_names']}")
    print(f"   Missing Ages: {row['missing_ages']}")
    print(f"   Missing Gender: {row['missing_gender']}")
    print(f"   Missing Voter IDs: {row['missing_voter_id']}")
    print()
    
    # 5. Potential family clusters (same father/husband name)
    large_families = pd.read_sql_query("""
        SELECT father_name, COUNT(*) as count 
        FROM voters 
        WHERE father_name IS NOT NULL AND father_name != '' 
        GROUP BY father_name 
        HAVING COUNT(*) > 5 
        ORDER BY count DESC
        LIMIT 10
    """, conn)
    
    if not large_families.empty:
        print("5. LARGE FAMILY CLUSTERS (Same father name, >5 people):")
        for _, row in large_families.iterrows():
            print(f"   Father: '{row['father_name']}' - {row['count']} children registered")
        print()
    
    # 6. Gender inconsistencies
    gender_issues = pd.read_sql_query("""
        SELECT name, gender, father_name, husband_name, voter_id
        FROM voters 
        WHERE (gender = 'Female' AND husband_name IS NULL AND father_name IS NULL)
           OR (gender = 'Male' AND husband_name IS NOT NULL)
        ORDER BY name
    """, conn)
    
    if not gender_issues.empty:
        print("6. POTENTIAL GENDER INCONSISTENCIES:")
        for _, row in gender_issues.head(10).iterrows():
            issue = "Male with husband name" if row['gender'] == 'Male' and row['husband_name'] else "Female without father/husband"
            print(f"   {row['name']} ({row['gender']}) - {issue} - ID: {row['voter_id']}")
        print()
    
    conn.close()

def search_voter(search_term):
    """Search for specific voters"""
    conn = connect_db()
    
    query = """
        SELECT name, age, gender, father_name, husband_name, house_number, voter_id
        FROM voters 
        WHERE LOWER(name) LIKE LOWER(?) 
           OR LOWER(father_name) LIKE LOWER(?) 
           OR LOWER(husband_name) LIKE LOWER(?)
           OR voter_id LIKE ?
        ORDER BY name
    """
    
    search_pattern = f"%{search_term}%"
    results = pd.read_sql_query(query, conn, params=[search_pattern, search_pattern, search_pattern, search_pattern])
    
    if not results.empty:
        print(f"\n=== SEARCH RESULTS FOR '{search_term}' ===")
        for _, row in results.iterrows():
            print(f"Name: {row['name']}")
            print(f"  Age: {row['age']}, Gender: {row['gender']}")
            print(f"  Father: {row['father_name']}")
            print(f"  Husband: {row['husband_name']}")
            print(f"  Address: {row['house_number']}")
            print(f"  Voter ID: {row['voter_id']}")
            print()
    else:
        print(f"No results found for '{search_term}'")
    
    conn.close()

def custom_query(sql_query):
    """Execute custom SQL query"""
    conn = connect_db()
    try:
        results = pd.read_sql_query(sql_query, conn)
        print("\n=== CUSTOM QUERY RESULTS ===")
        print(results.to_string(index=False))
    except Exception as e:
        print(f"Error executing query: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    # Run basic analysis
    basic_stats()
    find_suspicious_patterns()
    
    # Interactive mode
    print("\n=== INTERACTIVE MODE ===")
    print("Commands:")
    print("  search <name/id> - Search for voters")
    print("  query <sql> - Execute custom SQL query")
    print("  stats - Show basic statistics again")
    print("  suspicious - Show suspicious patterns again")
    print("  quit - Exit")
    
    while True:
        try:
            command = input("\nEnter command: ").strip()
            
            if command.lower() == 'quit':
                break
            elif command.lower() == 'stats':
                basic_stats()
            elif command.lower() == 'suspicious':
                find_suspicious_patterns()
            elif command.startswith('search '):
                search_term = command[7:]
                search_voter(search_term)
            elif command.startswith('query '):
                sql_query = command[6:]
                custom_query(sql_query)
            else:
                print("Unknown command. Try 'search <term>', 'query <sql>', 'stats', 'suspicious', or 'quit'")
        
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")