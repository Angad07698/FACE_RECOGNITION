"""
Show all registered users in the system
"""

import mysql.connector
from config import Config
from tabulate import tabulate

try:
    # Connect to database
    conn = mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME
    )
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("📊 REGISTERED USERS IN SYSTEM")
    print("="*60)
    
    # Get users with their stats
    cursor.execute("""
        SELECT 
            u.id,
            u.name,
            u.created_at,
            u.last_seen,
            u.visit_count,
            COUNT(f.id) as sample_count
        FROM users u
        LEFT JOIN face_encodings f ON u.id = f.user_id
        GROUP BY u.id
        ORDER BY u.name
    """)
    
    users = cursor.fetchall()
    
    if not users:
        print("\n❌ No users registered in the system!")
    else:
        print(f"\n✅ TOTAL REGISTERED USERS: {len(users)}")
        print("-" * 80)
        
        # Prepare data for table
        table_data = []
        for user in users:
            user_id, name, created, last_seen, visits, samples = user
            last_seen = str(last_seen)[:19] if last_seen else "Never"
            created = str(created)[:19] if created else "Unknown"
            
            table_data.append([
                user_id,
                name,
                samples,
                visits,
                created,
                last_seen
            ])
        
        # Print table
        headers = ["ID", "Name", "Samples", "Visits", "Added On", "Last Seen"]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))
        
        # Summary
        total_samples = sum(row[2] for row in table_data)
        total_visits = sum(row[3] for row in table_data)
        print(f"\n📈 SUMMARY:")
        print(f"  • Total Users: {len(users)}")
        print(f"  • Total Face Samples: {total_samples}")
        print(f"  • Total Visits: {total_visits}")
        print(f"  • Average Samples/User: {total_samples/len(users):.1f}")
    
    cursor.close()
    conn.close()
    
except mysql.connector.Error as err:
    print(f"❌ MySQL Error: {err}")
except Exception as e:
    print(f"❌ Error: {e}")

input("\nPress Enter to exit...")