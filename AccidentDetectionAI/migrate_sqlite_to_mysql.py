"""
Migrate Data from SQLite to MySQL
Run this script to transfer all your predictions from SQLite to MySQL
"""

import sqlite3
import pymysql
from datetime import datetime

print("=" * 60)
print("SQLite to MySQL Migration Script")
print("=" * 60)

# Configuration
SQLITE_DB = 'accident_prediction.db'
MYSQL_HOST = 'localhost'
MYSQL_USER = 'root'
MYSQL_PASSWORD = 'jennet123'
MYSQL_DB = 'accident_detection'
MYSQL_PORT = 3306

try:
    # Connect to SQLite
    print("\n📂 Connecting to SQLite database...")
    sqlite_conn = sqlite3.connect(SQLITE_DB)
    sqlite_cursor = sqlite_conn.cursor()
    
    # Check if table exists
    sqlite_cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='accident_prediction';")
    if not sqlite_cursor.fetchone():
        print("❌ No 'accident_prediction' table found in SQLite database!")
        print("Nothing to migrate.")
        exit()
    
    # Get all data from SQLite
    sqlite_cursor.execute("SELECT * FROM accident_prediction")
    rows = sqlite_cursor.fetchall()
    
    if len(rows) == 0:
        print("⚠️ SQLite database is empty. Nothing to migrate.")
        sqlite_conn.close()
        exit()
    
    print(f"✅ Found {len(rows)} records in SQLite database")
    
    # Connect to MySQL
    print("\n🔌 Connecting to MySQL database...")
    mysql_conn = pymysql.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DB,
        port=MYSQL_PORT
    )
    mysql_cursor = mysql_conn.cursor()
    
    print("✅ Connected to MySQL database")
    
    # Check if table exists in MySQL
    mysql_cursor.execute("SHOW TABLES LIKE 'accident_prediction'")
    if not mysql_cursor.fetchone():
        print("\n⚠️ Table 'accident_prediction' doesn't exist in MySQL!")
        print("Please run your Flask app once to create the table:")
        print("   python app.py")
        mysql_conn.close()
        sqlite_conn.close()
        exit()
    
    # Clear existing data in MySQL (optional - comment out if you want to keep existing data)
    print("\n🗑️ Clearing existing data in MySQL (if any)...")
    mysql_cursor.execute("DELETE FROM accident_prediction")
    mysql_conn.commit()
    
    # Insert data into MySQL
    print("\n📤 Migrating data to MySQL...")
    
    success_count = 0
    error_count = 0
    
    for row in rows:
        try:
            sql = """
            INSERT INTO accident_prediction 
            (id, speed, brake_status, vehicle_tilt, weather_condition, 
             road_condition, time_of_day, driver_fatigue, prediction_result, 
             risk_probability, timestamp, location)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            mysql_cursor.execute(sql, row)
            success_count += 1
            
        except Exception as e:
            print(f"❌ Error migrating record ID {row[0]}: {e}")
            error_count += 1
    
    # Commit all changes
    mysql_conn.commit()
    
    # Verify migration
    mysql_cursor.execute("SELECT COUNT(*) FROM accident_prediction")
    mysql_count = mysql_cursor.fetchone()[0]
    
    print("\n" + "=" * 60)
    print("MIGRATION COMPLETE!")
    print("=" * 60)
    print(f"✅ Successfully migrated: {success_count} records")
    if error_count > 0:
        print(f"❌ Failed to migrate: {error_count} records")
    print(f"📊 Total records in MySQL: {mysql_count}")
    print("=" * 60)
    
    # Show sample data
    print("\n📋 Sample data in MySQL:")
    mysql_cursor.execute("SELECT id, speed, prediction_result, timestamp FROM accident_prediction LIMIT 5")
    sample_data = mysql_cursor.fetchall()
    
    for record in sample_data:
        print(f"   ID: {record[0]} | Speed: {record[1]} km/h | Result: {record[2]} | Time: {record[3]}")
    
    # Close connections
    sqlite_conn.close()
    mysql_conn.close()
    
    print("\n✅ Migration successful! You can now delete accident_prediction.db if you want.")
    print("💡 Tip: Keep a backup of accident_prediction.db just in case!")
    
except sqlite3.Error as e:
    print(f"\n❌ SQLite Error: {e}")
    
except pymysql.Error as e:
    print(f"\n❌ MySQL Error: {e}")
    print("\nCheck:")
    print("  1. MySQL server is running")
    print("  2. Database 'accident_detection' exists")
    print("  3. Username and password are correct")
    print("  4. Run 'python app.py' once to create tables")
    
except Exception as e:
    print(f"\n❌ Unexpected Error: {e}")

print("\n" + "=" * 60)