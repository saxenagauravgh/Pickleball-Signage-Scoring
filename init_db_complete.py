"""
Enhanced Database Initialization for Pickleball Premier League 2025
- Complete secure schema with admin authentication
- Team data based on official tournament structure
- Production-ready initialization
"""

import sqlite3
import datetime
import hashlib
import os

# Security configuration
SALT = "ppl2025_salt_secure"

def hash_password(password: str) -> str:
    """Create secure hash of password using PBKDF2"""
    return hashlib.pbkdf2_hmac('sha256', password.encode(), SALT.encode(), 100000).hex()

def init_database(db_path="pickleball_tournament.db"):
    """Initialize complete secure database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("🏓 Initializing Pickleball Premier League 2025 Database...")
    print("=" * 65)

    # Create all tables
    create_tables(cursor)
    
    # Check if already initialized
    cursor.execute("SELECT value FROM db_meta WHERE key = 'data_initialized'")
    result = cursor.fetchone()
    
    if result:
        print("✅ Database already initialized.")
        print("💡 Use reset_tournament_complete.py to reset if needed.")
        conn.close()
        return

    # Clear any existing data
    clear_existing_data(cursor)
    
    # Insert initial data
    insert_initial_data(cursor)
    
    # Mark as initialized
    cursor.execute("""
        INSERT OR REPLACE INTO db_meta (key, value)
        VALUES ('data_initialized', 'true')
    """)
    
    cursor.execute("""
        INSERT OR REPLACE INTO db_meta (key, value)
        VALUES ('initialized_at', ?)
    """, (datetime.datetime.now().isoformat(),))

    # Log initialization
    cursor.execute("""
        INSERT INTO audit_log (user_type, action, details)
        VALUES ('system', 'database_initialization', 'Complete secure database initialized')
    """)

    conn.commit()
    conn.close()

    print("\n🚀 DATABASE INITIALIZATION COMPLETED SUCCESSFULLY!")
    print("✅ Production Features Added:")
    print("   - Secure admin authentication with hashed passwords")
    print("   - Enhanced match schema with player names and titles")
    print("   - Flight standings with automatic point calculation")
    print("   - Comprehensive audit logging system")
    print("   - Auto-cleanup functionality for expired matches")
    print("\n📊 Tournament Setup Complete:")
    print("   - Flight A: 5 teams")
    print("   - Flight B: 4 teams")
    print("   - Flight C: 4 teams")
    print("   - Total: 13 teams initialized")
    print("\n🔑 Admin Access:")
    print("   - Default Username: admin")
    print("   - Default Password: admin2025")
    print("   - ⚠️  IMPORTANT: Change password immediately after first login!")
    print("   - Master Password: Available via PPL_MASTER_PASSWORD environment variable")

def create_tables(cursor):
    """Create all database tables with complete schema"""
    
    # Teams table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            captain TEXT NOT NULL,
            flight TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Enhanced matches table with all fields
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team1 TEXT NOT NULL,
            team2 TEXT NOT NULL,
            event_type TEXT NOT NULL,
            stage TEXT NOT NULL,
            court TEXT,
            pin TEXT UNIQUE,
            status TEXT DEFAULT 'scheduled',
            team1_score INTEGER DEFAULT 0,
            team2_score INTEGER DEFAULT 0,
            scheduled_time TIMESTAMP,
            started_time TIMESTAMP,
            completed_time TIMESTAMP,
            player1_name TEXT,
            player2_name TEXT,
            match_title TEXT,
            flight_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Announcements table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Enhanced audit log table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_type TEXT NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            ip_address TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Flight standings table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS flight_standings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_name TEXT UNIQUE NOT NULL,
            flight TEXT NOT NULL,
            matches_played INTEGER DEFAULT 0,
            wins INTEGER DEFAULT 0,
            losses INTEGER DEFAULT 0,
            points INTEGER DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Secure admin authentication table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin_auth (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Database metadata table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS db_meta (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)

    print("✅ Database tables created successfully!")

def clear_existing_data(cursor):
    """Clear any existing data for fresh initialization"""
    tables = ['teams', 'flight_standings', 'announcements', 'matches', 'audit_log', 'admin_auth']
    
    for table in tables:
        cursor.execute(f'DELETE FROM {table}')
    
    print("✅ Existing data cleared for fresh initialization")

def insert_initial_data(cursor):
    """Insert all initial tournament data"""
    
    # Official flight data from tournament files
    flights_data = {
        'A': ['Maruti Nandan', 'Sumit Kushvaha', 'Umakant Shrivastav', 'Narendra Maurya', 'Ankit Tiwari'],
        'B': ['Surendra Yadav', 'Rajesh Kumar Patidar', 'Ravindra Jangid', 'Ravikant Patel'],
        'C': ['Nirmal Sisodiya', 'Avanish Ojha', 'Mohammed Shohrab', 'Ishant Dave']
    }

    print("\n📝 Inserting team data...")
    
    # Insert teams and standings
    for flight, captains in flights_data.items():
        for captain in captains:
            team_name = f"Team {captain.split()[0]}"
            
            try:
                cursor.execute("""
                    INSERT INTO teams (name, captain, flight)
                    VALUES (?, ?, ?)
                """, (team_name, captain, flight))

                cursor.execute("""
                    INSERT INTO flight_standings (team_name, flight)
                    VALUES (?, ?)
                """, (team_name, flight))

                print(f"   ✅ Added: {team_name} (Captain: {captain}) to Flight {flight}")
                
            except sqlite3.Error as e:
                print(f"   ❌ Error inserting team {team_name}: {e}")

    # Comprehensive default announcements
    default_announcements = [
        ("Welcome", "Welcome to Pickleball Premier League 2025! Tournament starts September 5th, 2025"),
        ("Instructions", "Please report 30 minutes before your scheduled match time"),
        ("Dress Code", "All players must wear official team T-shirts provided by organizing committee"),
        ("Venue", "Indoor Sports Complex, MPS Building, RRCAT Indore"),
        ("Contact", "For queries: staffclub@rrcat.gov.in | Phone: 0731-2488680"),
        ("Format", "Team-based competition with 7 events including Singles and Doubles"),
        ("Safety", "Follow all safety protocols and maintain sportsmanship at all times"),
        ("Updates", "All match updates and results displayed on this digital signage system"),
        ("Scoring", "Matches scored live using secure PIN-based system"),
        ("Registration", "Entry fee: Rs. 400/- per player (inclusive of team T-shirt)"),
        ("Tournament Committee", "Organized by RRCAT Staff Club - Activity Incharge: Dr. Ravindra Jangir"),
        ("Events", "7 official events: Singles Open/35+, Doubles Open, Mixed Doubles, Beginner categories")
    ]

    print("\n📢 Inserting announcements...")
    for title, content in default_announcements:
        cursor.execute("""
            INSERT INTO announcements (title, content)
            VALUES (?, ?)
        """, (title, content))
        print(f"   ✅ Added announcement: {title}")

    # Initialize secure admin authentication
    print("\n🔑 Setting up admin authentication...")
    default_admin_password = "admin2025"
    password_hash = hash_password(default_admin_password)
    
    cursor.execute("""
        INSERT INTO admin_auth (id, username, password_hash)
        VALUES (1, 'admin', ?)
    """, (password_hash,))
    
    print(f"   ✅ Admin user created with default password: {default_admin_password}")
    print("   ⚠️  CRITICAL SECURITY: Change password immediately after first login!")
    
    # Create initial audit entry
    cursor.execute("""
        INSERT INTO audit_log (user_type, action, details)
        VALUES ('system', 'initial_setup', 'System initialized with secure admin and tournament data')
    """)
    
    print("   ✅ Audit logging system activated")

def migrate_existing_database(db_path="pickleball_tournament.db"):
    """Migrate existing database to complete secure schema"""
    
    if not os.path.exists(db_path):
        print("❌ Database file not found. Use init_database() instead.")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("🔄 MIGRATING TO COMPLETE SECURE SCHEMA")
    print("=" * 45)

    # Check current schema and add missing tables/columns
    try:
        # Check if admin_auth table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='admin_auth'")
        if not cursor.fetchone():
            cursor.execute("""
                CREATE TABLE admin_auth (
                    id INTEGER PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Set default admin password
            default_password = "admin2025"
            password_hash = hash_password(default_password)
            cursor.execute("""
                INSERT INTO admin_auth (id, username, password_hash)
                VALUES (1, 'admin', ?)
            """, (password_hash,))
            
            print(f"✅ Created admin authentication table")
            print(f"✅ Default admin password: {default_password}")

        # Check for enhanced match fields
        cursor.execute("PRAGMA table_info(matches)")
        columns = [column[1] for column in cursor.fetchall()]

        new_match_fields = [
            ('player1_name', 'TEXT'),
            ('player2_name', 'TEXT'), 
            ('match_title', 'TEXT'),
            ('flight_name', 'TEXT')
        ]

        for field_name, field_type in new_match_fields:
            if field_name not in columns:
                cursor.execute(f"ALTER TABLE matches ADD COLUMN {field_name} {field_type}")
                print(f"✅ Added column: {field_name}")
            else:
                print(f"✅ Column exists: {field_name}")

        # Add missing announcements if needed
        cursor.execute("SELECT title FROM announcements")
        existing_titles = [ann[0] for ann in cursor.fetchall()]
        
        new_announcements = [
            ("Safety", "Follow all safety protocols and maintain sportsmanship at all times"),
            ("Updates", "All match updates and results displayed on this digital signage system"),
            ("Scoring", "Matches scored live using secure PIN-based system"),
            ("Registration", "Entry fee: Rs. 400/- per player (inclusive of team T-shirt)"),
            ("Tournament Committee", "Organized by RRCAT Staff Club - Activity Incharge: Dr. Ravindra Jangir"),
            ("Events", "7 official events: Singles Open/35+, Doubles Open, Mixed Doubles, Beginner categories")
        ]

        for title, content in new_announcements:
            if title not in existing_titles:
                cursor.execute("""
                    INSERT INTO announcements (title, content)
                    VALUES (?, ?)
                """, (title, content))
                print(f"✅ Added announcement: {title}")

        # Log the migration
        cursor.execute("""
            INSERT INTO audit_log (user_type, action, details)
            VALUES ('system', 'database_migration', 'Database migrated to complete secure schema')
        """)

        conn.commit()
        conn.close()

        print("\n✅ DATABASE MIGRATION COMPLETED!")
        print("✅ Enhanced security features added")
        print("✅ All existing data preserved")
        
    except Exception as e:
        print(f"❌ Migration error: {e}")
        conn.rollback()
        conn.close()

def verify_database(db_path="pickleball_tournament.db"):
    """Comprehensive database verification"""
    
    if not os.path.exists(db_path):
        print("❌ Database file not found!")
        return False

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("\n📊 COMPLETE DATABASE VERIFICATION REPORT")
    print("=" * 55)

    # Check schema completeness
    cursor.execute("PRAGMA table_info(matches)")
    columns = [column[1] for column in cursor.fetchall()]
    
    print("\n🔧 Schema Status:")
    required_fields = ['player1_name', 'player2_name', 'match_title', 'flight_name']
    schema_complete = True
    for field in required_fields:
        status = "✅" if field in columns else "❌"
        if field not in columns:
            schema_complete = False
        print(f"   {status} {field}")

    # Check admin auth table
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='admin_auth'")
    admin_table_exists = cursor.fetchone() is not None
    print(f"   {'✅' if admin_table_exists else '❌'} admin_auth table")

    # Team distribution verification
    cursor.execute("""
        SELECT flight, COUNT(*) as count
        FROM teams
        GROUP BY flight
        ORDER BY flight
    """)
    flights = cursor.fetchall()

    print("\n👥 Team Distribution:")
    expected_counts = {'A': 5, 'B': 4, 'C': 4}
    total_teams = 0
    teams_correct = True
    
    for flight, count in flights:
        expected = expected_counts.get(flight, 0)
        status = "✅" if count == expected else f"❌ (expected {expected})"
        if count != expected:
            teams_correct = False
        print(f"   Flight {flight}: {count} teams {status}")
        total_teams += count
        
        # List teams in flight
        cursor.execute("""
            SELECT name, captain
            FROM teams
            WHERE flight = ?
            ORDER BY name
        """, (flight,))
        teams = cursor.fetchall()
        
        for team_name, captain in teams:
            print(f"      - {team_name} (Captain: {captain})")
    
    print(f"\n   Total Teams: {total_teams}")

    # Data summary
    cursor.execute("SELECT COUNT(*) FROM announcements")
    ann_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM flight_standings")
    standings_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM matches")
    matches_count = cursor.fetchone()[0]
    
    print(f"\n📊 Data Summary:")
    print(f"   Announcements: {ann_count}")
    print(f"   Flight standings entries: {standings_count}")
    print(f"   Matches created: {matches_count}")

    # Match status breakdown if any exist
    if matches_count > 0:
        cursor.execute("SELECT status, COUNT(*) FROM matches GROUP BY status")
        match_status = cursor.fetchall()
        
        print(f"\n🏓 Match Status Breakdown:")
        for status, count in match_status:
            print(f"   {status.title()}: {count}")

    # Admin authentication verification
    if admin_table_exists:
        cursor.execute("SELECT username, created_at FROM admin_auth WHERE id = 1")
        admin_info = cursor.fetchone()
        if admin_info:
            print(f"\n🔑 Admin User: {admin_info[0]} (Created: {admin_info[1]})")
        else:
            print("\n❌ No admin user found!")
            schema_complete = False

    # Initialization status
    cursor.execute("SELECT value FROM db_meta WHERE key = 'initialized_at'")
    result = cursor.fetchone()
    
    if result:
        init_time = datetime.datetime.fromisoformat(result[0])
        print(f"\n⏰ Initialized: {init_time.strftime('%Y-%m-%d %H:%M:%S')}")

    conn.close()
    
    # Overall status
    all_good = schema_complete and admin_table_exists and teams_correct and total_teams == 13
    
    if all_good:
        print(f"\n🚀 DATABASE IS PRODUCTION READY!")
        print(f"✅ All systems verified and operational")
    else:
        print(f"\n⚠️ DATABASE NEEDS ATTENTION")
        if not schema_complete:
            print("   - Schema incomplete")
        if not admin_table_exists:
            print("   - Admin authentication missing")
        if not teams_correct:
            print("   - Team configuration incorrect")
    
    return all_good

if __name__ == "__main__":
    print("🏓 Pickleball Premier League 2025 - Complete Secure Database Setup")
    print("=" * 70)
    
    # Check if database exists and determine action
    db_exists = os.path.exists("pickleball_tournament.db")
    
    if db_exists:
        # Check if it has the enhanced schema
        conn = sqlite3.connect("pickleball_tournament.db")
        cursor = conn.cursor()
        
        # Check for admin_auth table (indicates complete schema)
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='admin_auth'")
        has_complete_schema = cursor.fetchone() is not None
        conn.close()
        
        if has_complete_schema:
            print("✅ Complete database detected.")
            choice = input("\nChoose option:\n1. Verify database\n2. Reset completely\nEnter choice (1-2): ")
            
            if choice == "1":
                verify_database()
            elif choice == "2":
                confirm = input("⚠️ This will delete ALL data. Continue? (yes/no): ")
                if confirm.lower() == 'yes':
                    os.remove("pickleball_tournament.db")
                    init_database()
                    verify_database()
        else:
            print("📡 Legacy database detected.")
            choice = input("\nChoose option:\n1. Migrate to complete schema\n2. Initialize fresh\n3. Verify only\nEnter choice (1-3): ")
            
            if choice == "1":
                migrate_existing_database()
                verify_database()
            elif choice == "2":
                confirm = input("⚠️ This will delete existing data. Continue? (yes/no): ")
                if confirm.lower() == 'yes':
                    os.remove("pickleball_tournament.db")
                    init_database()
                    verify_database()
            else:
                verify_database()
    else:
        print("🆕 No database found - initializing complete secure database...")
        init_database()
        verify_database()

    print(f"\n🎯 READY FOR TOURNAMENT!")
    print(f"1. Run: streamlit run app_complete_secure.py")
    print(f"2. Default admin login: admin/admin2025")
    print(f"3. Change password after first login!")
    print(f"4. Set PPL_MASTER_PASSWORD environment variable for emergency access")
    print(f"5. Tournament starts September 5th, 2025! 🏓🏆")