"""
Complete Tournament Reset Script for Pickleball Premier League 2025
- Production-ready reset options with enhanced security
- Safe database operations with comprehensive verification
- Support for all deployment scenarios
"""

import sqlite3
import datetime
import os
import hashlib
import shutil

# Security configuration (matches main app)
SALT = "ppl2025_salt_secure"

def hash_password(password: str) -> str:
    """Create secure hash of password using PBKDF2"""
    return hashlib.pbkdf2_hmac('sha256', password.encode(), SALT.encode(), 100000).hex()

def init_database(db_path="pickleball_tournament.db"):
    """Initialize database using complete initialization"""
    try:
        from init_db_complete import init_database as complete_init
        complete_init(db_path)
        return True
    except ImportError:
        print("❌ init_db_complete.py not found. Please ensure it's in the same directory.")
        return False

def verify_database_schema(db_path="pickleball_tournament.db"):
    """Comprehensive database schema verification"""
    if not os.path.exists(db_path):
        print(f"❌ Database file {db_path} not found!")
        return False

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("\n📊 COMPLETE DATABASE SCHEMA VERIFICATION")
    print("=" * 50)

    try:
        # Check for admin_auth table (critical for security)
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='admin_auth'")
        has_admin_auth = cursor.fetchone() is not None
        
        # Check enhanced matches table
        cursor.execute("PRAGMA table_info(matches)")
        columns = [column[1] for column in cursor.fetchall()]
        
        required_fields = ['player1_name', 'player2_name', 'match_title', 'flight_name']
        schema_complete = all(field in columns for field in required_fields)
        
        # Security verification
        print(f"🔑 Admin Authentication Table: {'✅ Present' if has_admin_auth else '❌ Missing'}")
        print(f"🏓 Enhanced Match Schema: {'✅ Complete' if schema_complete else '❌ Incomplete'}")
        
        if not schema_complete:
            print("   Missing enhanced fields:")
            for field in required_fields:
                if field not in columns:
                    print(f"      - {field}")

        # Verify admin user exists
        if has_admin_auth:
            cursor.execute("SELECT username FROM admin_auth WHERE id = 1")
            admin_user = cursor.fetchone()
            print(f"🔐 Admin User: {'✅ Configured' if admin_user else '❌ Missing'}")
        
        # Team verification
        cursor.execute("SELECT flight, COUNT(*) FROM teams GROUP BY flight")
        flights = cursor.fetchall()
        
        print(f"\n👥 Team Distribution Verification:")
        expected_counts = {'A': 5, 'B': 4, 'C': 4}
        total = 0
        teams_correct = True
        
        for flight, count in flights:
            expected = expected_counts.get(flight, 0)
            status = "✅" if count == expected else f"❌ Expected {expected}"
            if count != expected:
                teams_correct = False
            print(f"   Flight {flight}: {count} teams {status}")
            total += count
        
        print(f"   Total: {total} teams")
        
        # Overall assessment
        all_good = has_admin_auth and schema_complete and teams_correct and total == 13
        
        if all_good:
            print(f"\n🚀 DATABASE IS PRODUCTION READY!")
        else:
            print(f"\n⚠️ DATABASE REQUIRES ATTENTION")
            
        return all_good
        
    except Exception as e:
        print(f"❌ Schema verification error: {e}")
        return False
    finally:
        conn.close()

def show_tournament_status(db_path="pickleball_tournament.db"):
    """Comprehensive tournament status dashboard"""
    if not os.path.exists(db_path):
        print("❌ Database file not found!")
        print("💡 Run option 5 to initialize the database.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("\n🏓 COMPREHENSIVE TOURNAMENT STATUS DASHBOARD")
    print("=" * 60)

    try:
        # Tournament timeline
        cursor.execute("SELECT value FROM db_meta WHERE key = 'tournament_started'")
        result = cursor.fetchone()
        if result:
            start_time = datetime.datetime.fromisoformat(result[0])
            print(f"📅 Tournament Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            print("📅 Tournament Status: Not started")
            
        # Current date/time for countdown
        now = datetime.datetime.now()
        tournament_date = datetime.datetime(2025, 9, 5, 0, 0)  # September 5th, 2025
        
        if now < tournament_date:
            days_remaining = (tournament_date - now).days + 1
            print(f"⏰ Days until tournament: {days_remaining}")
        else:
            print(f"🏓 Tournament is LIVE!")

        # Match statistics with detailed breakdown
        cursor.execute("""
            SELECT status, COUNT(*)
            FROM matches
            GROUP BY status
            ORDER BY 
                CASE status 
                    WHEN 'scheduled' THEN 1
                    WHEN 'in_progress' THEN 2
                    WHEN 'completed' THEN 3
                    WHEN 'abandoned' THEN 4
                    ELSE 5
                END
        """)
        match_stats = cursor.fetchall()
        
        print(f"\n🏓 Match Statistics:")
        if match_stats:
            total_matches = 0
            for status, count in match_stats:
                icon = {
                    'scheduled': '📅',
                    'in_progress': '⚡',
                    'completed': '✅',
                    'abandoned': '❌'
                }.get(status, '❓')
                print(f"   {icon} {status.title()}: {count}")
                total_matches += count
            print(f"   📊 Total: {total_matches}")
        else:
            print("   📝 No matches created yet")

        # Real-time court status
        print(f"\n🏟️ Live Court Status:")
        courts = ["Court 1", "Court 2"]
        
        for court in courts:
            # Check for active match
            cursor.execute("""
                SELECT team1, team2, started_time, team1_score, team2_score
                FROM matches 
                WHERE court = ? AND status = 'in_progress'
            """, (court,))
            active_match = cursor.fetchone()
            
            if active_match:
                print(f"   🔴 {court}: OCCUPIED")
                print(f"      {active_match[0]} vs {active_match[1]}")
                print(f"      Score: {active_match[3]} - {active_match[4]}")
                print(f"      Started: {format_datetime(active_match[2])}")
            else:
                # Check for recent completed match
                cursor.execute("""
                    SELECT team1, team2, completed_time, team1_score, team2_score
                    FROM matches 
                    WHERE court = ? AND status = 'completed'
                    ORDER BY completed_time DESC LIMIT 1
                """, (court,))
                completed_match = cursor.fetchone()
                
                if completed_match and not is_match_expired(completed_match[2], 10):
                    winner = completed_match[0] if completed_match[3] > completed_match[4] else completed_match[1]
                    print(f"   🟡 {court}: SHOWING RESULT")
                    print(f"      Winner: {winner}")
                    print(f"      Final: {completed_match[3]} - {completed_match[4]}")
                else:
                    print(f"   🟢 {court}: AVAILABLE")

        # Team performance summary
        cursor.execute("""
            SELECT flight, COUNT(*) as teams,
                   AVG(CAST(wins AS FLOAT)) as avg_wins,
                   AVG(CAST(points AS FLOAT)) as avg_points
            FROM flight_standings
            GROUP BY flight
            ORDER BY flight
        """)
        flight_stats = cursor.fetchall()
        
        print(f"\n🏆 Flight Performance Summary:")
        for flight, team_count, avg_wins, avg_points in flight_stats:
            print(f"   Flight {flight}: {team_count} teams")
            print(f"      Avg Wins: {avg_wins:.1f} | Avg Points: {avg_points:.1f}")

        # System health indicators
        cursor.execute("SELECT COUNT(*) FROM announcements WHERE active = 1")
        active_announcements = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM admin_auth")
        admin_users = cursor.fetchone()[0]
        
        print(f"\n⚙️ System Health:")
        print(f"   📢 Active Announcements: {active_announcements}")
        print(f"   🔐 Admin Users: {admin_users}")
        
        # Recent activity (last 10 entries)
        cursor.execute("""
            SELECT user_type, action, details, timestamp
            FROM audit_log
            ORDER BY timestamp DESC
            LIMIT 10
        """)
        recent_logs = cursor.fetchall()
        
        print(f"\n📋 Recent Activity (Last 10):")
        if recent_logs:
            for user_type, action, details, timestamp in recent_logs:
                icon = {'admin': '🔧', 'scorer': '⚡', 'system': '⚙️'}.get(user_type, '👤')
                print(f"   {icon} {timestamp}: {action}")
                if details:
                    print(f"      └─ {details}")
        else:
            print("   📝 No activity logged")

    except Exception as e:
        print(f"❌ Error retrieving status: {e}")
    finally:
        conn.close()

def reset_matches_only(db_path="pickleball_tournament.db"):
    """Reset only matches and standings, preserve teams and settings"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("🔄 RESETTING MATCHES AND STANDINGS...")
    print("=" * 45)
    
    try:
        # Get counts before deletion
        cursor.execute('SELECT COUNT(*) FROM matches')
        match_count = cursor.fetchone()[0]
        
        # Delete all matches
        cursor.execute('DELETE FROM matches')
        
        # Reset flight standings to zero
        cursor.execute("""
            UPDATE flight_standings
            SET matches_played = 0, wins = 0, losses = 0, points = 0,
                updated_at = CURRENT_TIMESTAMP
        """)
        standings_reset = cursor.rowcount
        
        # Log the reset
        cursor.execute("""
            INSERT INTO audit_log (user_type, action, details)
            VALUES ('admin', 'reset_matches', 'Matches and standings reset via management script')
        """)
        
        conn.commit()
        
        print("✅ MATCHES RESET COMPLETED SUCCESSFULLY!")
        print(f"   - {match_count} matches deleted")
        print(f"   - {standings_reset} team standings reset to zero")
        print("   - Teams and admin settings preserved")
        print("   - Announcements preserved")
        print("   - Database schema maintained")
        
    except Exception as e:
        print(f"❌ Error during reset: {e}")
        conn.rollback()
    finally:
        conn.close()

def reset_for_tournament_start(db_path="pickleball_tournament.db"):
    """Comprehensive tournament start preparation"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("🚀 PREPARING TOURNAMENT FOR FRESH START...")
    print("=" * 50)
    
    try:
        # Delete all matches
        cursor.execute('SELECT COUNT(*) FROM matches')
        match_count = cursor.fetchone()[0]
        cursor.execute('DELETE FROM matches')
        
        # Reset flight standings
        cursor.execute("""
            UPDATE flight_standings
            SET matches_played = 0, wins = 0, losses = 0, points = 0,
                updated_at = CURRENT_TIMESTAMP
        """)
        standings_reset = cursor.rowcount
        
        # Clean old audit logs (keep important system entries)
        cursor.execute("""
            DELETE FROM audit_log
            WHERE action NOT IN (
                'database_initialization', 
                'database_migration',
                'tournament_start_reset',
                'password_change',
                'initial_setup'
            )
        """)
        
        # Set tournament start timestamp
        cursor.execute("""
            INSERT OR REPLACE INTO db_meta (key, value)
            VALUES ('tournament_started', ?)
        """, (datetime.datetime.now().isoformat(),))
        
        # Log tournament start
        cursor.execute("""
            INSERT INTO audit_log (user_type, action, details)
            VALUES ('admin', 'tournament_start_reset', 'Tournament prepared for fresh start - all systems ready')
        """)
        
        conn.commit()
        
        print("✅ TOURNAMENT START PREPARATION COMPLETED!")
        print(f"   - {match_count} matches cleared")
        print(f"   - {standings_reset} team standings reset")
        print("   - Tournament start time logged")
        print("   - Teams ready for competition")
        print("   - Admin authentication preserved")
        print("   - System fully prepared for live tournament")
        
    except Exception as e:
        print(f"❌ Error during preparation: {e}")
        conn.rollback()
    finally:
        conn.close()

def complete_database_reset(db_path="pickleball_tournament.db"):
    """Complete database reset with enhanced security confirmation"""
    print("🔥 COMPLETE DATABASE RESET - DANGER ZONE")
    print("=" * 50)
    print("⚠️ WARNING: This will permanently delete ALL tournament data!")
    print("   - All teams and their records")
    print("   - All matches and scores")
    print("   - All announcements")
    print("   - Admin passwords and settings")
    print("   - Complete audit trail")
    print("   - Flight standings and statistics")
    
    # Enhanced confirmation process
    print("\n🔐 SECURITY CONFIRMATION REQUIRED")
    confirmation_phrase = "DELETE ALL TOURNAMENT DATA"
    user_input = input(f"Type '{confirmation_phrase}' exactly to confirm: ")
    
    if user_input != confirmation_phrase:
        print("❌ Reset cancelled - confirmation phrase not matched exactly")
        return
    
    secondary_confirm = input("Type 'YES' to proceed with complete deletion: ")
    if secondary_confirm != "YES":
        print("❌ Reset cancelled - secondary confirmation failed")
        return
    
    # Create backup before deletion
    backup_path = create_backup_before_reset(db_path)
    
    # Delete database file
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"✅ Deleted existing database: {db_path}")
    
    # Reinitialize with complete secure setup
    if init_database(db_path):
        print("✅ COMPLETE RESET FINISHED SUCCESSFULLY!")
        print("✅ Database reinitialized with complete secure schema")
        print("✅ Default admin password: admin2025")
        print("🔑 CRITICAL: Change password immediately after first login!")
        if backup_path:
            print(f"💾 Backup saved at: {backup_path}")
    else:
        print("❌ Failed to reinitialize database")

def create_backup_before_reset(db_path="pickleball_tournament.db"):
    """Create backup before destructive operations"""
    if not os.path.exists(db_path):
        return None
    
    try:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"backup_before_reset_{timestamp}_{db_path}"
        shutil.copy2(db_path, backup_path)
        print(f"💾 Backup created: {backup_path}")
        return backup_path
    except Exception as e:
        print(f"⚠️ Backup failed: {e}")
        return None

def migrate_to_complete_schema(db_path="pickleball_tournament.db"):
    """Migrate legacy database to complete secure schema"""
    if not os.path.exists(db_path):
        print("❌ Database file not found!")
        return
    
    try:
        from init_db_complete import migrate_existing_database
        migrate_existing_database(db_path)
        print("✅ Migration completed successfully!")
        
        # Verify migration
        if verify_database_schema(db_path):
            print("✅ Migration verification passed!")
        else:
            print("⚠️ Migration completed but verification found issues")
            
    except ImportError:
        print("❌ Migration module not found. Ensure init_db_complete.py is available.")

def create_database_backup(db_path="pickleball_tournament.db"):
    """Create comprehensive database backup"""
    if not os.path.exists(db_path):
        print("❌ Database file not found!")
        return None
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"ppl2025_backup_{timestamp}.db"
    
    try:
        shutil.copy2(db_path, backup_path)
        
        # Verify backup
        backup_conn = sqlite3.connect(backup_path)
        backup_cursor = backup_conn.cursor()
        backup_cursor.execute("SELECT COUNT(*) FROM teams")
        team_count = backup_cursor.fetchone()[0]
        backup_conn.close()
        
        print(f"✅ Database backup created successfully!")
        print(f"📁 Location: {backup_path}")
        print(f"📊 Contains {team_count} teams and all tournament data")
        print(f"💾 Size: {os.path.getsize(backup_path)} bytes")
        
        return backup_path
    except Exception as e:
        print(f"❌ Backup failed: {e}")
        return None

def format_datetime(dt_str):
    """Format datetime for display"""
    if not dt_str:
        return "Not set"
    try:
        dt = datetime.datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
        return dt.strftime("%d/%m/%Y %H:%M")
    except:
        return dt_str

def is_match_expired(completed_time, minutes=10):
    """Check if match is expired"""
    if not completed_time:
        return False
    try:
        completed_dt = datetime.datetime.fromisoformat(completed_time.replace('Z', '+00:00'))
        now = datetime.datetime.now()
        return (now - completed_dt).total_seconds() > (minutes * 60)
    except:
        return False

def main():
    """Enhanced interactive menu with comprehensive options"""
    print("🏓 PICKLEBALL PREMIER LEAGUE 2025 - COMPLETE TOURNAMENT MANAGEMENT")
    print("=" * 75)
    print("🔒 Production-Ready Reset & Management Tool with Enhanced Security")
    
    while True:
        print("\n" + "="*60)
        print("SELECT MANAGEMENT OPTION:")
        print("1. 📊 Show comprehensive tournament status")
        print("2. 🔄 Reset matches only (preserve teams & settings)")
        print("3. 🚀 Reset for tournament start (complete preparation)")
        print("4. 🔥 Complete database reset (DELETE ALL - DANGER)")
        print("5. 🏗️ Initialize fresh database")
        print("6. 📡 Migrate to complete secure schema")
        print("7. ✅ Verify database schema & integrity")
        print("8. 💾 Create database backup")
        print("9. 🚪 Exit")
        print("="*60)
        
        choice = input("\nEnter your choice (1-9): ").strip()
        
        if choice == '1':
            show_tournament_status()
            
        elif choice == '2':
            print("\n⚠️ MATCH RESET CONFIRMATION:")
            print("This will delete ALL matches and reset team standings to zero.")
            print("Teams, announcements, and admin settings will be preserved.")
            print("This action is useful for tournament day preparation.")
            
            confirm = input("\nProceed with match reset? (yes/no): ")
            if confirm.lower() == 'yes':
                reset_matches_only()
            else:
                print("❌ Operation cancelled")
                
        elif choice == '3':
            print("\n🚀 TOURNAMENT START PREPARATION:")
            print("This will prepare the system for tournament start by:")
            print("- Clearing all matches and resetting standings")
            print("- Marking tournament as officially started")
            print("- Cleaning audit logs (keeping important entries)")
            print("- Preserving teams and admin settings")
            
            confirm = input("\nPrepare for tournament start? (yes/no): ")
            if confirm.lower() == 'yes':
                reset_for_tournament_start()
            else:
                print("❌ Operation cancelled")
                
        elif choice == '4':
            print("\n🔥 COMPLETE DATABASE RESET - EXTREME CAUTION REQUIRED")
            print("⚠️ This will permanently destroy ALL tournament data!")
            complete_database_reset()
                
        elif choice == '5':
            if os.path.exists("pickleball_tournament.db"):
                print("⚠️ Database already exists!")
                confirm = input("Delete existing database and create fresh? (yes/no): ")
                if confirm.lower() == 'yes':
                    backup_path = create_backup_before_reset("pickleball_tournament.db")
                    os.remove("pickleball_tournament.db")
                    if init_database():
                        print("✅ Fresh database initialized!")
                        if backup_path:
                            print(f"💾 Old database backed up to: {backup_path}")
                else:
                    print("❌ Operation cancelled")
            else:
                if init_database():
                    print("✅ Fresh database initialized!")
                    
        elif choice == '6':
            print("\n📡 SCHEMA MIGRATION:")
            print("This will upgrade your existing database to the complete secure schema.")
            print("All existing data will be preserved.")
            
            confirm = input("\nProceed with migration? (yes/no): ")
            if confirm.lower() == 'yes':
                migrate_to_complete_schema()
            else:
                print("❌ Operation cancelled")
                
        elif choice == '7':
            verify_database_schema()
            
        elif choice == '8':
            backup_path = create_database_backup()
            if backup_path:
                print(f"✅ Backup operation completed successfully!")
                
        elif choice == '9':
            print("\n👋 Thank you for using Pickleball Premier League 2025!")
            print("🏓 Tournament Management System - Production Ready!")
            print("🎯 Ready for an amazing tournament experience!")
            break
            
        else:
            print("❌ Invalid choice. Please select 1-9.")
        
        input("\n⏳ Press Enter to continue...")

if __name__ == "__main__":
    main()