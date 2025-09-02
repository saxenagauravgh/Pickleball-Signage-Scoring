"""
Pickleball Premier League 2025 - Complete Production Application
A comprehensive tournament management system with public display, scorer, and admin interfaces
"""

import streamlit as st
import sqlite3
import pandas as pd
import datetime
import random
import string
import time
import hashlib
import json
import os
from typing import Dict, List, Optional, Tuple

# Page configuration
st.set_page_config(
    page_title="Pickleball Premier League 2025",
    page_icon="🏓", 
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Security Configuration
MASTER_PASSWORD = os.getenv("PPL_MASTER_PASSWORD", "dev_master_2025_ppl!")
SALT = "ppl2025_salt_secure"

def hash_password(password: str) -> str:
    """Create secure hash of password using PBKDF2"""
    return hashlib.pbkdf2_hmac('sha256', password.encode(), SALT.encode(), 100000).hex()

def verify_password(password: str, hashed: str) -> bool:
    """Verify password against hash"""
    return hash_password(password) == hashed

# Enhanced CSS with golden ratio proportions and large fonts
def load_css():
    st.markdown("""
    <style>
    /* Modern Professional Styling with Enhanced Fonts */
    :root {
        --primary-gradient-1: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --primary-gradient-2: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        --success-color: #4CAF50;
        --error-color: #FF5722;
        --info-color: #2196F3;
        --text-primary: #333333;
        --text-secondary: #666666;
        --bg-light: #f8f9ff;
        --shadow-card: 0 8px 32px rgba(0, 0, 0, 0.1);
        --shadow-team: 0 4px 12px rgba(0, 0, 0, 0.2);
        --border-radius: 12px;
    }

    .main > div { padding-top: 1rem; }

    /* Enhanced Player Names - Large and Legible */
    .player-name-display {
        font-size: 24px !important;
        font-weight: 700 !important;
        color: white !important;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.3) !important;
        margin: 8px 0 !important;
        line-height: 1.2 !important;
    }

    /* Enhanced Scoring Interface - Much Larger Fonts */
    .score-display-huge, .score-large {
        font-size: 120px !important;
        font-weight: 900 !important;
        color: #1a237e !important;
        text-align: center !important;
        line-height: 1 !important;
        margin: 30px 0 !important;
        text-shadow: 4px 4px 8px rgba(0,0,0,0.3) !important;
        background: linear-gradient(135deg, #e3f2fd, #bbdefb) !important;
        padding: 25px !important;
        border-radius: 20px !important;
        border: 4px solid #1976d2 !important;
    }

    /* Large scoring buttons - Enhanced */
    .stButton > button {
        font-size: 40px !important;
        font-weight: bold !important;
        padding: 35px 45px !important;
        margin: 20px 10px !important;
        border-radius: 20px !important;
        height: 110px !important;
        min-width: 160px !important;
        box-shadow: 0 8px 25px rgba(0,0,0,0.3) !important;
        transition: all 0.3s ease !important;
    }

    .stButton > button:hover {
        transform: translateY(-5px) !important;
        box-shadow: 0 12px 30px rgba(0,0,0,0.4) !important;
    }

    /* VS Divider Enhancement */
    .vs-divider {
        font-size: 42px !important;
        font-weight: 900 !important;
        color: #667eea !important;
        text-align: center !important;
        padding: 70px 0 !important;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.2) !important;
    }

    /* Admin Login Banner - High Contrast */
    .admin-login-banner {
        background: linear-gradient(135deg, #1a237e 0%, #283593 100%) !important;
        color: #FFFFFF !important;
        padding: 40px !important;
        border-radius: 20px !important;
        text-align: center !important;
        margin: 30px 0 !important;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.3) !important;
    }

    .admin-login-title {
        font-size: 36px !important;
        font-weight: 900 !important;
        color: #FFFFFF !important;
        margin-bottom: 15px !important;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.4) !important;
        letter-spacing: 1px !important;
    }

    .admin-login-subtitle {
        font-size: 20px !important;
        color: #E8EAF6 !important;
        margin-bottom: 25px !important;
        font-weight: 500 !important;
    }

    /* Scorer Login Banner - High Contrast */
    .scorer-login-banner {
        background: linear-gradient(135deg, #2e7d32 0%, #388e3c 100%) !important;
        color: #FFFFFF !important;
        padding: 40px !important;
        border-radius: 20px !important;
        text-align: center !important;
        margin: 30px 0 !important;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.3) !important;
    }

    .scorer-login-title {
        font-size: 36px !important;
        font-weight: 900 !important;
        color: #FFFFFF !important;
        margin-bottom: 15px !important;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.4) !important;
        letter-spacing: 1px !important;
    }

    .scorer-login-subtitle {
        font-size: 20px !important;
        color: #E8F5E8 !important;
        margin-bottom: 25px !important;
        font-weight: 500 !important;
    }

    .auto-refresh-indicator {
        position: fixed;
        top: 10px;
        right: 10px;
        background: var(--success-color);
        color: white;
        padding: 8px 15px;
        border-radius: 25px;
        font-size: 12px;
        font-weight: bold;
        z-index: 1000;
        animation: pulse 2s infinite;
    }

    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }

    .flight-header {
        padding: 20px;
        border-radius: var(--border-radius);
        margin: 15px 0;
        text-align: center;
        font-size: 24px;
        font-weight: 800;
        color: white;
        text-transform: uppercase;
    }

    .flight-a { background: linear-gradient(135deg, #2E86AB, #4A90C2); }
    .flight-b { background: linear-gradient(135deg, #A23B72, #C4348D); }
    .flight-c { background: linear-gradient(135deg, #F18F01, #FF9F00); }

    .announcements-banner {
        background: var(--primary-gradient-1);
        color: white;
        padding: 20px;
        border-radius: 16px;
        margin: 30px 0;
        overflow: hidden;
    }

    .announcement-text {
        font-size: 18px;
        font-weight: 600;
        animation: scroll-left 45s linear infinite;
        white-space: nowrap;
    }

    @keyframes scroll-left {
        0% { transform: translateX(100%); }
        100% { transform: translateX(-100%); }
    }

    .login-container {
        max-width: 400px;
        margin: 50px auto;
        padding: 40px;
        background: white;
        border-radius: 16px;
        box-shadow: var(--shadow-card);
    }

    @media (max-width: 768px) {
        .stContainer { padding: 10px; }
        .score-display-huge, .score-large { font-size: 90px !important; padding: 20px !important; }
        .player-name-display { font-size: 20px !important; }
        .stButton > button { font-size: 34px !important; padding: 30px 40px !important; height: 95px !important; }
        .admin-login-title, .scorer-login-title { font-size: 28px !important; }
        .admin-login-subtitle, .scorer-login-subtitle { font-size: 16px !important; }
        .vs-divider { font-size: 36px !important; }
    }
    </style>
    """, unsafe_allow_html=True)

def get_db_connection():
    """Get database connection with error handling"""
    try:
        if not os.path.exists("pickleball_tournament.db"):
            st.error("⚠️ Database not found. Please run 'python init_db_enhanced.py' first.")
            st.stop()
        return sqlite3.connect("pickleball_tournament.db")
    except sqlite3.Error as e:
        st.error(f"❌ Database connection error: {e}")
        st.stop()

def execute_query(query, params=None):
    """Execute query with comprehensive error handling"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
            
        results = cursor.fetchall()
        conn.commit()
        conn.close()
        return results
    except sqlite3.Error as e:
        st.error(f"❌ Database error: {e}")
        return []

def log_action(user_type, action, details=None):
    """Log user actions for audit trail"""
    try:
        execute_query("""
            INSERT INTO audit_log (user_type, action, details, timestamp) 
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        """, (user_type, action, details))
    except Exception as e:
        print(f"Error logging action: {e}")

# Utility Functions
def generate_pin():
    """Generate secure 6-digit PIN"""
    return ''.join(random.choices(string.digits, k=6))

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
    """Check if match is expired (older than specified minutes)"""
    if not completed_time:
        return False
    try:
        completed_dt = datetime.datetime.fromisoformat(completed_time.replace('Z', '+00:00'))
        now = datetime.datetime.now()
        return (now - completed_dt).total_seconds() > (minutes * 60)
    except:
        return False

def cleanup_expired_matches():
    """Auto-cleanup expired completed matches"""
    try:
        completed_matches = execute_query("""
            SELECT id, completed_time FROM matches 
            WHERE status = 'completed' AND completed_time IS NOT NULL
        """)
        
        removed_count = 0
        for match_id, completed_time in completed_matches:
            if is_match_expired(completed_time, 10):
                execute_query("DELETE FROM matches WHERE id = ?", (match_id,))
                removed_count += 1
        
        if removed_count > 0:
            log_action('system', 'auto_cleanup', f'Removed {removed_count} expired matches')
            
    except Exception as e:
        print(f"Error in auto cleanup: {e}")

# Authentication Functions
def init_admin_password():
    """Initialize admin password if not exists"""
    try:
        result = execute_query("SELECT password_hash FROM admin_auth WHERE id = 1")
        if not result:
            default_password = "admin2025"
            password_hash = hash_password(default_password)
            execute_query("""
                INSERT OR REPLACE INTO admin_auth (id, username, password_hash, created_at)
                VALUES (1, 'admin', ?, CURRENT_TIMESTAMP)
            """, (password_hash,))
            print(f"✅ Default admin password set: {default_password}")
    except Exception as e:
        print(f"Error initializing admin password: {e}")

def authenticate_admin(password):
    """Secure admin authentication"""
    try:
        # Check master password first
        if password == MASTER_PASSWORD:
            st.session_state.admin_authenticated = True
            st.session_state.user_type = 'admin'
            st.session_state.is_master_login = True
            log_action('admin', 'master_login', 'Master password used for emergency access')
            return True
        
        # Check regular admin password
        result = execute_query("SELECT password_hash FROM admin_auth WHERE id = 1")
        if result and verify_password(password, result[0][0]):
            st.session_state.admin_authenticated = True
            st.session_state.user_type = 'admin'
            st.session_state.is_master_login = False
            log_action('admin', 'login', 'Admin logged in successfully')
            return True
        
        return False
    except Exception as e:
        st.error(f"Authentication error: {e}")
        return False

def authenticate_scorer(pin):
    """Authenticate scorer with PIN"""
    try:
        matches = execute_query("""
            SELECT id, team1, team2, court, event_type, status
            FROM matches 
            WHERE pin = ? AND status IN ('scheduled', 'in_progress')
        """, (pin,))
        
        if matches:
            match = matches[0]
            st.session_state.scorer_authenticated = True
            st.session_state.user_type = 'scorer'
            st.session_state.current_match_id = match[0]
            st.session_state.scorer_pin = pin
            
            # Auto-start if scheduled
            if match[5] == 'scheduled':
                execute_query("""
                    UPDATE matches 
                    SET status = 'in_progress', started_time = CURRENT_TIMESTAMP 
                    WHERE id = ?
                """, (match[0],))
            
            log_action('scorer', 'login', f'Scorer authenticated for match {match[0]}')
            return True
        
        return False
    except Exception as e:
        st.error(f"Scorer authentication error: {e}")
        return False

def change_admin_password(old_password, new_password):
    """Change admin password with validation"""
    try:
        # Verify old password
        result = execute_query("SELECT password_hash FROM admin_auth WHERE id = 1")
        if not result or not verify_password(old_password, result[0][0]):
            return False, "Current password is incorrect"
        
        # Update password
        new_hash = hash_password(new_password)
        execute_query("""
            UPDATE admin_auth 
            SET password_hash = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = 1
        """, (new_hash,))
        
        log_action('admin', 'password_change', 'Admin password changed successfully')
        return True, "Password changed successfully"
    except Exception as e:
        return False, f"Error changing password: {e}"

# Court Management
def is_court_available_for_start(court_name, exclude_match_id=None):
    """Check if court is available for starting matches"""
    query = "SELECT COUNT(*) FROM matches WHERE court = ? AND status = 'in_progress'"
    params = [court_name]
    
    if exclude_match_id:
        query += " AND id != ?"
        params.append(exclude_match_id)
    
    result = execute_query(query, params)
    return result[0][0] == 0 if result else True

def is_court_occupied(court_name):
    """Check if court has active matches"""
    result = execute_query("""
        SELECT COUNT(*) FROM matches 
        WHERE court = ? AND status = 'in_progress'
    """, (court_name,))
    return result[0][0] > 0 if result else False

# Main Application
def main():
    """Main application with enhanced UI and security"""
    load_css()
    
    # Initialize admin password
    init_admin_password()
    
    # Run auto-cleanup
    cleanup_expired_matches()
    
    # Initialize session state - DEFAULT AUTO-REFRESH ON, MENU HIDDEN
    if 'page' not in st.session_state:
        st.session_state.page = "public"
    if 'auto_refresh_enabled' not in st.session_state:
        st.session_state.auto_refresh_enabled = True  # DEFAULT ON
    if 'header_visible' not in st.session_state:
        st.session_state.header_visible = False  # DEFAULT HIDDEN
    if 'refresh_counter' not in st.session_state:
        st.session_state.refresh_counter = 0
    
    # Auto-refresh indicator (always visible when enabled)
    if st.session_state.auto_refresh_enabled:
        st.markdown("""
        <div class="auto-refresh-indicator">
            🔄 Auto-Refresh Active
        </div>
        """, unsafe_allow_html=True)
    
    # Header controls (always visible)
    col1, col2 = st.columns([1, 3])
    
    with col1:
        # Menu toggle (always visible)
        toggle_text = "📋 Show Menu" if not st.session_state.header_visible else "❌ Hide Menu"
        if st.button(toggle_text, key="menu_toggle"):
            st.session_state.header_visible = not st.session_state.header_visible
            st.rerun()
    
    with col2:
        # Auto-refresh control (always visible, independent of menu)
        auto_refresh = st.checkbox(
            "🔄 Auto Refresh (5s)", 
            value=st.session_state.auto_refresh_enabled,
            key="auto_refresh_control"
        )
        st.session_state.auto_refresh_enabled = auto_refresh
    
    # Navigation menu (conditional)
    if st.session_state.header_visible:
        st.markdown("---")
        nav_col1, nav_col2, nav_col3, nav_col4, nav_col5 = st.columns([2, 1, 1, 1, 1])
        
        with nav_col1:
            st.markdown("### 🏓 Pickleball Premier League 2025")
        
        with nav_col2:
            if st.button("🏠 Public Display", key="nav_public"):
                st.session_state.page = "public"
                st.rerun()
        
        with nav_col3:
            if st.button("⚡ Scorer", key="nav_scorer"):
                st.session_state.page = "scorer"
                st.rerun()
        
        with nav_col4:
            if st.button("🔧 Admin", key="nav_admin"):
                st.session_state.page = "admin"
                st.rerun()
        
        with nav_col5:
            if st.button("🔄 Manual Refresh", key="manual_refresh"):
                st.rerun()
        
        st.markdown("---")
    else:
        # Minimal header when menu hidden
        st.markdown("### 🏓 PPL 2025")
    
    # Route to interfaces
    if st.session_state.page == "scorer":
        render_scorer_interface()
    elif st.session_state.page == "admin":
        render_admin_interface()
    else:
        render_public_display()

def render_public_display():
    """Enhanced public display with golden ratio layout"""
    
    # Golden ratio layout (1.618:1)
    # Single column layout for scorecards and standings
    left_col, right_col = st.columns([2, 1])
    
    with left_col:
        st.markdown("## 🏟️ Live Scores")
        render_scorecards()
        
        st.markdown("## 📅 Upcoming Matches")
        render_upcoming_matches()
    
    with right_col:
        st.markdown("## 🏆 Flight Standings")
        render_flight_standings()
        
    
    # Announcements banner
    render_announcements()
    
    # Auto-refresh logic with stability
    if st.session_state.auto_refresh_enabled:
        st.session_state.refresh_counter += 1
        
        # Stable refresh
        refresh_placeholder = st.empty()
        
        with refresh_placeholder:
            for i in range(5, 0, -1):
                st.caption(f"🔄 Next refresh in {i}s...")
                time.sleep(1)
        
        refresh_placeholder.empty()
        st.rerun()

def render_scorecards():
    """Render professional-grade scorecards with distinct visual styling for each court"""
    courts = ["Court 1", "Court 2"]
    
    for i, court in enumerate(courts):
        # Determine scorecard styling - distinct gradients for each court
        if i == 0:  # Court 1 - Blue theme
            gradient = "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
            border_color = "#667eea"
        else:  # Court 2 - Pink theme  
            gradient = "linear-gradient(135deg, #f093fb 0%, #f5576c 100%)"
            border_color = "#f5576c"
        
        # Get match data
        active_matches = execute_query("""
            SELECT id, team1, team2, team1_score, team2_score, event_type, 
                   status, started_time, player1_name, player2_name, match_title
            FROM matches 
            WHERE court = ? AND status = 'in_progress'
            ORDER BY started_time DESC LIMIT 1
        """, (court,))
        
        completed_matches = execute_query("""
            SELECT id, team1, team2, team1_score, team2_score, event_type, 
                   status, completed_time, player1_name, player2_name, match_title
            FROM matches 
            WHERE court = ? AND status = 'completed'
            ORDER BY completed_time DESC LIMIT 1
        """, (court,))
        
        match = None
        status = "AVAILABLE"
        status_color = "#4CAF50"  # Green
        
        if active_matches:
            match = active_matches[0]
            status = "🔴 IN PROGRESS"
            status_color = "#FF5722"  # Red
        elif completed_matches and not is_match_expired(completed_matches[0][7], 10):
            match = completed_matches[0]
            status = "✅ COMPLETED"
            status_color = "#2196F3"  # Blue
        
        # Create professional scorecard with distinct styling
        with st.container():
            # Court header with distinct gradient
            st.markdown(f"""
            <div style="
                background: {gradient};
                padding: 25px;
                border-radius: 20px 20px 0 0;
                margin: 25px 0 0 0;
                text-align: center;
                color: white;
                box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
            ">
                <h2 style="margin: 0; font-size: 32px; font-weight: 800; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">🏟️ {court}</h2>
                <div style="
                    background: {status_color};
                    display: inline-block;
                    padding: 12px 25px;
                    border-radius: 30px;
                    margin-top: 15px;
                    font-size: 18px;
                    font-weight: 700;
                    text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
                ">{status}</div>
            </div>
            """, unsafe_allow_html=True)
            
            if match:
                # Match content area
                st.markdown(f"""
                <div style="
                    background: white;
                    padding: 35px;
                    border-radius: 0 0 20px 20px;
                    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
                    margin: 0 0 25px 0;
                    border: 4px solid {border_color};
                    border-top: none;
                ">
                """, unsafe_allow_html=True)
                
                # Match title if exists
                if match[10]:
                    st.markdown(f"""
                    <div style="
                        text-align: center;
                        font-size: 20px;
                        font-weight: 700;
                        color: {border_color};
                        margin-bottom: 25px;
                        padding: 15px;
                        background: #f8f9ff;
                        border-radius: 12px;
                    ">🏆 {match[10]}</div>
                    """, unsafe_allow_html=True)
                
                # Team vs Team layout
                team1_col, vs_col, team2_col = st.columns([3, 1, 3])
                
                with team1_col:
                    winner1 = match[6] == 'completed' and match[3] > match[4]
                    team1_bg = "#4CAF50" if winner1 else "#2196F3"
                    team1_name = match[1][:20] if len(match[1]) <= 20 else match[1][:17] + "..."
                    
                    st.markdown(f"""
                    <div style="
                        background: {team1_bg};
                        color: white;
                        padding: 25px;
                        border-radius: 15px;
                        text-align: center;
                        margin-bottom: 15px;
                        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
                    ">
                        <div style="font-size: 22px; font-weight: 800; margin-bottom: 10px; color: white; text-shadow: 1px 1px 2px rgba(0,0,0,0.3);">
                            {'🏆 ' if winner1 else ''}{team1_name}
                        </div>
                        <div style="font-size: 56px; font-weight: 900; line-height: 1; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
                            {match[3]}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if match[8]:
                        player1_name = match[8][:18] if len(match[8]) <= 18 else match[8][:15] + "..."
                        st.markdown(f"""
                        <div style="
                            text-align: center;
                            font-size: 20px;
                            color: #666;
                            font-style: italic;
                            font-weight: 600;
                        ">👤 {player1_name}</div>
                        """, unsafe_allow_html=True)
                
                with vs_col:
                    st.markdown("""
                    <div style="
                        text-align: center;
                        font-size: 28px;
                        font-weight: 900;
                        color: #667eea;
                        padding: 50px 0;
                    ">VS</div>
                    """, unsafe_allow_html=True)
                
                with team2_col:
                    winner2 = match[6] == 'completed' and match[4] > match[3]
                    team2_bg = "#4CAF50" if winner2 else "#FF5722"
                    team2_name = match[2][:20] if len(match[2]) <= 20 else match[2][:17] + "..."
                    
                    st.markdown(f"""
                    <div style="
                        background: {team2_bg};
                        color: white;
                        padding: 25px;
                        border-radius: 15px;
                        text-align: center;
                        margin-bottom: 15px;
                        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
                    ">
                        <div style="font-size: 22px; font-weight: 800; margin-bottom: 10px; color: white; text-shadow: 1px 1px 2px rgba(0,0,0,0.3);">
                            {'🏆 ' if winner2 else ''}{team2_name}
                        </div>
                        <div style="font-size: 56px; font-weight: 900; line-height: 1; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">
                            {match[4]}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if match[9]:
                        player2_name = match[9][:18] if len(match[9]) <= 18 else match[9][:15] + "..."
                        st.markdown(f"""
                        <div style="
                            text-align: center;
                            font-size: 20px;
                            color: #666;
                            font-style: italic;
                            font-weight: 600;
                        ">👤 {player2_name}</div>
                        """, unsafe_allow_html=True)
                
                # Match information
                time_label = "Started" if match[6] == 'in_progress' else "Completed"
                event_name = match[5][:35] if len(match[5]) <= 35 else match[5][:32] + "..."
                
                st.markdown(f"""
                <div style="
                    background: #f8f9ff;
                    padding: 20px;
                    border-radius: 12px;
                    margin-top: 25px;
                    text-align: center;
                    border-left: 5px solid {border_color};
                ">
                    <div style="font-size: 18px; font-weight: 700; color: #333;">
                        🎯 {event_name}
                    </div>
                    <div style="font-size: 16px; color: #666;">
                        📅 {time_label}: {format_datetime(match[7])}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                # Available court
                st.markdown(f"""
                <div style="
                    background: white;
                    padding: 70px 35px;
                    border-radius: 0 0 20px 20px;
                    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
                    margin: 0 0 25px 0;
                    border: 4px solid #4CAF50;
                    border-top: none;
                    text-align: center;
                ">
                    <div style="font-size: 40px; color: #4CAF50; margin-bottom: 20px;">⚡</div>
                    <div style="font-size: 28px; font-weight: 700; color: #333; margin-bottom: 12px;">Ready for Next Match</div>
                    <div style="font-size: 18px; color: #666; font-weight: 500;">Court is available for play</div>
                </div>
                """, unsafe_allow_html=True)
def render_upcoming_matches():
    """Render upcoming matches list"""
    matches = execute_query("""
        SELECT team1, team2, event_type, stage, court, scheduled_time, 
               player1_name, player2_name, match_title, flight_name
        FROM matches 
        WHERE status = 'scheduled'
        ORDER BY scheduled_time ASC
        LIMIT 8
    """)
    
    if matches:
        for match in matches:
            with st.container():
                # Match title
                if match[8]:  # match_title
                    st.markdown(f"**🏆 {match[8]}**")
                
                # Teams
                st.markdown(f"### {match[0]} vs {match[1]}")
                
                # Players if available
                if match[6] or match[7]:
                    player1 = match[6] or "TBD"
                    player2 = match[7] or "TBD"
                    st.caption(f"👥 {player1} vs {player2}")
                
                # Match details
                flight_info = f" • Flight {match[9]}" if match[9] else ""
                st.write(f"🏟️ **{match[4] or 'Court TBD'}** • 🎯 {match[2]}")
                st.write(f"📊 {match[3]}{flight_info}")
                st.caption(f"⏰ {format_datetime(match[5])}")
                
                st.divider()
    else:
        st.info("📅 No upcoming matches scheduled")

def render_flight_standings():
    """Render flight standings with color coding"""
    flights = ['A', 'B', 'C']
    colors = ['flight-a', 'flight-b', 'flight-c']
    
    for flight, color in zip(flights, colors):
        st.markdown(f'<div class="flight-header {color}">✈️ Flight {flight}</div>', 
                   unsafe_allow_html=True)
        
        standings = execute_query("""
            SELECT team_name, matches_played, wins, losses, points
            FROM flight_standings 
            WHERE flight = ?
            ORDER BY points DESC, wins DESC, team_name ASC
        """, (flight,))
        
        if standings:
            df = pd.DataFrame(standings, 
                            columns=['Team', 'Played', 'Wins', 'Losses', 'Points'])
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.write(f"No teams in Flight {flight}")

def render_announcements():
    """Render scrolling announcements"""
    announcements = execute_query("""
        SELECT title, content FROM announcements WHERE active = 1
    """)
    
    if announcements:
        announcement_text = " • ".join([f"{ann[0]}: {ann[1]}" for ann in announcements])
        st.markdown(f"""
        <div class="announcements-banner">
            <div class="announcement-text">📢 {announcement_text}</div>
        </div>
        """, unsafe_allow_html=True)

def render_scorer_interface():
    """Enhanced scorer interface"""
    if not st.session_state.get('scorer_authenticated', False):
        render_scorer_login()
        return
    
    # Get current match
    match_id = st.session_state.current_match_id
    match_data = execute_query("""
        SELECT id, team1, team2, team1_score, team2_score, event_type, court, 
               status, player1_name, player2_name, match_title
        FROM matches WHERE id = ?
    """, (match_id,))
    
    if not match_data:
        st.error("❌ Match not found!")
        st.session_state.scorer_authenticated = False
        return
    
    match = match_data[0]
    
    # Header
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        st.info(f"**🏟️ Court:** {match[6]}")
    with col2:
        st.info(f"**🎯 Event:** {match[5]}")
    with col3:
        if st.button("🚪 Logout", type="secondary"):
            st.session_state.scorer_authenticated = False
            st.rerun()
    
    # Match title
    if match[10]:
        st.markdown(f"## 🏆 {match[10]}")
    
    st.markdown("## ⚡ Live Scoring")
    
    # Current scores display
    team1, team2 = match[1], match[2]
    score1, score2 = match[3], match[4]
    player1, player2 = match[8] or "", match[9] or ""
    
    # Team 1 side
    col1, vs_col, col2 = st.columns([2, 1, 2])
    
    with col1:
        st.markdown(f"### {team1}")
        if player1:
            st.caption(f"👤 {player1}")
        
        st.markdown(f"<div class='score-large'>{score1}</div>", unsafe_allow_html=True)
        
        # Score controls
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            if st.button("➕ Add Point", key="team1_plus", use_container_width=True):
                update_score(match_id, score1 + 1, score2)
                st.rerun()
        with btn_col2:
            if st.button("➖ Remove Point", key="team1_minus", 
                        disabled=(score1 <= 0), use_container_width=True):
                update_score(match_id, score1 - 1, score2)
                st.rerun()
    
    with vs_col:
        st.markdown("<div class='vs-divider'>VS</div>", unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"### {team2}")
        if player2:
            st.caption(f"👤 {player2}")
        
        st.markdown(f"<div class='score-large'>{score2}</div>", unsafe_allow_html=True)
        
        # Score controls
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            if st.button("➕ Add Point", key="team2_plus", use_container_width=True):
                update_score(match_id, score1, score2 + 1)
                st.rerun()
        with btn_col2:
            if st.button("➖ Remove Point", key="team2_minus", 
                        disabled=(score2 <= 0), use_container_width=True):
                update_score(match_id, score1, score2 - 1)
                st.rerun()
    
    # Finish match
    st.markdown("## 🏁 Match Control")
    
    if st.button("🏁 Finish Match", type="primary", use_container_width=True):
        st.session_state.confirm_finish = True
    
    # Confirmation dialog
    if st.session_state.get('confirm_finish', False):
        st.warning("⚠️ **Confirm match completion**")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Yes, Finish Match", type="primary", use_container_width=True):
                finish_match(match_id)
                st.success("✅ Match completed successfully!")
                st.session_state.scorer_authenticated = False
                st.session_state.confirm_finish = False
                time.sleep(2)
                st.rerun()
        with col2:
            if st.button("❌ Cancel", use_container_width=True):
                st.session_state.confirm_finish = False
                st.rerun()

def render_scorer_login():
    """Scorer login interface"""
    st.markdown("""
    <div class="login-container">
        <h2>🔐 Scorer Login</h2>
        <p>Enter your 6-digit match PIN to access scoring</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("scorer_login", clear_on_submit=True):
        pin = st.text_input("Match PIN", type="password", max_chars=6, 
                           placeholder="Enter 6-digit PIN")
        submit = st.form_submit_button("🔓 Login", use_container_width=True)
        
        if submit and pin:
            if len(pin) == 6 and pin.isdigit():
                if authenticate_scorer(pin):
                    st.success("✅ Login successful! Loading match...")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("❌ Invalid PIN or no active match found")
            else:
                st.error("❌ PIN must be exactly 6 digits")

def render_admin_interface():
    """Enhanced admin interface with security"""
    if not st.session_state.get('admin_authenticated', False):
        render_admin_login()
        return
    
    # Admin header
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        master_badge = " 🔑 MASTER" if st.session_state.get('is_master_login', False) else ""
        st.markdown(f"## 🔧 Admin Dashboard{master_badge}")
    with col2:
        if st.button("🔑 Change Password", key="change_pwd_btn"):
            st.session_state.show_password_change = True
    with col3:
        if st.button("🚪 Logout", type="secondary"):
            st.session_state.admin_authenticated = False
            st.session_state.is_master_login = False
            st.rerun()
    
    # Password change modal
    if st.session_state.get('show_password_change', False):
        render_password_change()
        return
    
    # Admin tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📋 Matches", "👥 Teams", "📊 Standings", 
        "📢 Announcements", "🏟️ Courts", "🔍 Audit"
    ])
    
    with tab1:
        render_admin_matches()
    with tab2:
        render_admin_teams()
    with tab3:
        render_admin_standings()
    with tab4:
        render_admin_announcements()
    with tab5:
        render_admin_courts()
    with tab6:
        render_admin_audit()

def render_admin_login():
    """Secure admin login"""
    st.markdown("""
    <div class="login-container">
        <h2>🔐 Admin Login</h2>
        <p>Enter your administrator password</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("admin_login", clear_on_submit=True):
        password = st.text_input("Password", type="password", 
                                placeholder="Enter admin password")
        
        submit = st.form_submit_button("🔓 Login", use_container_width=True)
        
        if submit and password:
            if authenticate_admin(password):
                st.success("✅ Login successful! Loading dashboard...")
                time.sleep(1)
                st.rerun()
            else:
                st.error("❌ Invalid password")
    
    # Help text
    with st.expander("ℹ️ Login Help"):
        st.info("""
        **Default Password:** admin2025  
        **First Login:** Please change your password immediately after first login.  
        **Forgot Password:** Contact system administrator for master password reset.
        """)

def render_password_change():
    """Password change interface"""
    st.markdown("### 🔑 Change Admin Password")
    
    with st.form("change_password"):
        current_password = st.text_input("Current Password", type="password")
        new_password = st.text_input("New Password", type="password")
        confirm_password = st.text_input("Confirm New Password", type="password")
        
        col1, col2 = st.columns(2)
        with col1:
            submit = st.form_submit_button("💾 Change Password", use_container_width=True)
        with col2:
            if st.form_submit_button("❌ Cancel", use_container_width=True):
                st.session_state.show_password_change = False
                st.rerun()
        
        if submit:
            if not all([current_password, new_password, confirm_password]):
                st.error("❌ All fields are required")
            elif new_password != confirm_password:
                st.error("❌ New passwords do not match")
            elif len(new_password) < 6:
                st.error("❌ Password must be at least 6 characters")
            else:
                success, message = change_admin_password(current_password, new_password)
                if success:
                    st.success(f"✅ {message}")
                    st.session_state.show_password_change = False
                    time.sleep(2)
                    st.rerun()
                else:
                    st.error(f"❌ {message}")

def render_admin_matches():
    """Enhanced match management"""
    st.subheader("📋 Match Management")
    
    # Create match form
    with st.expander("➕ Create New Match"):
        with st.form("create_match"):
            col1, col2 = st.columns(2)
            
            with col1:
                teams = get_all_teams()
                if not teams:
                    st.error("No teams found! Initialize database first.")
                    return
                
                team1 = st.selectbox("Team 1", teams)
                team2 = st.selectbox("Team 2", teams)
                
                # Auto-populate player names from captain
                team1_captain = get_team_captain(team1)
                team2_captain = get_team_captain(team2)
                
                player1_name = st.text_input("Player 1 Name", value=team1_captain, key="create_player1_name")
                player2_name = st.text_input("Player 2 Name", value=team2_captain, key="create_player2_name")
            
            with col2:
                event_types = [
                    "Beginner Men's Singles Open", "Beginner Men's Singles 35+", 
                    "Beginner Men's Doubles Open", "Beginner Women's Singles", 
                    "Beginner Mixed Doubles", "Singles Open", "Doubles Open"
                ]
                event_type = st.selectbox("Event Type", event_types)
                
                stages = ["League", "Pre-quarterfinal", "Quarterfinal", "Semifinal", "Final"]
                stage = st.selectbox("Stage", stages)
                
                match_title = st.text_input("Match Title (Optional)", key="create_match_title")
                flight_name = st.selectbox("Flight", ["", "A", "B", "C"])
            
            # Court and scheduling
            col3, col4 = st.columns(2)
            with col3:
                courts = ["Court 1", "Court 2"]
                court = st.selectbox("Court", courts)
                
                # Court status display
                if is_court_occupied(court):
                    st.warning(f"⚠️ {court} is currently occupied")
                else:
                    st.success(f"✅ {court} is available")
            
            with col4:
                scheduled_date = st.date_input("Date", datetime.date.today())
                scheduled_time = st.time_input("Time", datetime.datetime.now().time())
            
            # Submit button
            if st.form_submit_button("🎯 Create Match", use_container_width=True):
                if team1 != team2:
                    scheduled_datetime = datetime.datetime.combine(scheduled_date, scheduled_time)
                    pin = generate_pin()
                    
                    execute_query("""
                        INSERT INTO matches 
                        (team1, team2, event_type, stage, court, pin, scheduled_time,
                         player1_name, player2_name, match_title, flight_name)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (team1, team2, event_type, stage, court, pin, 
                         scheduled_datetime.isoformat(), player1_name, player2_name, 
                         match_title, flight_name))
                    
                    log_action('admin', 'create_match', f'Created: {team1} vs {team2}')
                    st.success(f"✅ Match created! **PIN: {pin}**")
                    st.rerun()
                else:
                    st.error("❌ Teams must be different")
    
    # Match list
    render_match_list()

def render_match_list():
    """Enhanced match list with controls"""
    st.subheader("📋 Current Matches")
    
    matches = execute_query("""
        SELECT id, team1, team2, event_type, stage, court, pin, status, 
               team1_score, team2_score, scheduled_time, player1_name, player2_name,
               match_title, flight_name
        FROM matches 
        ORDER BY scheduled_time DESC
    """)
    
    if not matches:
        st.info("📝 No matches created yet")
        return
    
    for match in matches:
        match_id, team1, team2, event_type, stage, court, pin, status = match[:8]
        score1, score2, scheduled_time = match[8:11]
        player1, player2, title, flight = match[11:15]
        
        with st.container():
            # Match header
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                title_display = f" - {title}" if title else ""
                flight_display = f" (Flight {flight})" if flight else ""
                st.markdown(f"**{team1} vs {team2}**{title_display}{flight_display}")
                
                player_info = ""
                if player1 or player2:
                    player_info = f" | {player1 or 'TBD'} vs {player2 or 'TBD'}"
                
                st.caption(f"{event_type} | {stage} | {court} | PIN: {pin} | {status.upper()}{player_info}")
            
            # Status-specific controls
            if status == 'scheduled':
                with col2:
                    if st.button("✏️ Edit", key=f"edit_{match_id}"):
                        st.session_state[f"editing_{match_id}"] = True
                        st.rerun()
                
                with col3:
                    if is_court_available_for_start(court):
                        if st.button("▶️ Start", key=f"start_{match_id}"):
                            start_match(match_id)
                            st.rerun()
                    else:
                        st.error("Court Busy")
                
                with col4:
                    if st.button("🗑️ Delete", key=f"delete_{match_id}"):
                        execute_query("DELETE FROM matches WHERE id = ?", (match_id,))
                        log_action('admin', 'delete_match', f'Deleted match {match_id}')
                        st.rerun()
            
            elif status == 'in_progress':
                with col2:
                    st.info(f"Score: {score1} - {score2}")
                
                with col3:
                    if st.button("🏁 Finish", key=f"finish_{match_id}"):
                        finish_match(match_id)
                        st.rerun()
                
                with col4:
                    if st.button("🛑 Abandon", key=f"abandon_{match_id}"):
                        abandon_match(match_id)
                        st.rerun()
            
            elif status == 'abandoned':
                with col2:
                    st.warning("Abandoned")
                
                with col3:
                    if st.button("🧹 Remove", key=f"remove_ab_{match_id}"):
                        execute_query("DELETE FROM matches WHERE id = ?", (match_id,))
                        log_action('admin', 'remove_abandoned', f'Removed abandoned match {match_id}')
                        st.rerun()
                
                with col4:
                    if st.button("🔄 Restart", key=f"restart_{match_id}"):
                        restart_match(match_id)
                        st.rerun()
            
            elif status == 'completed':
                with col2:
                    winner = team1 if score1 > score2 else team2 if score2 > score1 else "Draw"
                    st.success(f"Winner: {winner}")
                
                with col3:
                    if st.button("🧹 Remove", key=f"remove_comp_{match_id}"):
                        execute_query("DELETE FROM matches WHERE id = ?", (match_id,))
                        log_action('admin', 'remove_completed', f'Removed completed match {match_id}')
                        st.rerun()
                
                with col4:
                    if st.button("🔄 Restart", key=f"restart_comp_{match_id}"):
                        restart_match(match_id)
                        st.rerun()
            
            st.divider()

def render_admin_teams():
    """Team management interface"""
    st.subheader("👥 Team Management")
    
    # Add team form
    with st.expander("➕ Add New Team"):
        with st.form("add_team"):
            col1, col2 = st.columns(2)
            with col1:
                team_name = st.text_input("Team Name")
                captain_name = st.text_input("Captain Name")
            with col2:
                flight = st.selectbox("Flight", ["A", "B", "C"])
            
            if st.form_submit_button("➕ Add Team", use_container_width=True):
                if team_name and captain_name:
                    try:
                        execute_query("""
                            INSERT INTO teams (name, captain, flight) 
                            VALUES (?, ?, ?)
                        """, (team_name, captain_name, flight))
                        
                        execute_query("""
                            INSERT INTO flight_standings (team_name, flight) 
                            VALUES (?, ?)
                        """, (team_name, flight))
                        
                        log_action('admin', 'add_team', f'Added: {team_name}')
                        st.success("✅ Team added successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error: {e}")
                else:
                    st.error("❌ All fields required")
    
    # Team list
    teams = execute_query("SELECT id, name, captain, flight FROM teams ORDER BY flight, name")
    
    if teams:
        # Team counts
        flight_counts = {}
        for team in teams:
            flight = team[3]
            flight_counts[flight] = flight_counts.get(flight, 0) + 1
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Flight A", flight_counts.get('A', 0))
        with col2:
            st.metric("Flight B", flight_counts.get('B', 0))
        with col3:
            st.metric("Flight C", flight_counts.get('C', 0))
        
        st.markdown("---")
        
        # Team details
        for team in teams:
            team_id, name, captain, flight = team
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write(f"**{name}** - {captain} (Flight {flight})")
            
            with col2:
                if st.button("✏️ Edit", key=f"edit_team_{team_id}"):
                    # Implementation for team editing
                    pass
            
            with col3:
                if st.button("🗑️ Delete", key=f"del_team_{team_id}"):
                    if st.session_state.get(f"confirm_del_{team_id}", False):
                        execute_query("DELETE FROM teams WHERE id = ?", (team_id,))
                        execute_query("DELETE FROM flight_standings WHERE team_name = ?", (name,))
                        log_action('admin', 'delete_team', f'Deleted: {name}')
                        st.success("Team deleted!")
                        st.rerun()
                    else:
                        st.session_state[f"confirm_del_{team_id}"] = True
                        st.error("Click again to confirm")
    else:
        st.info("No teams found. Please initialize database.")

def render_admin_standings():
    """Standings management"""
    st.subheader("📊 Flight Standings Management")
    
    # Manual update form
    with st.expander("🔧 Manual Update"):
        teams = get_all_teams()
        if teams:
            selected_team = st.selectbox("Select Team", teams)
            
            if selected_team:
                current = execute_query("""
                    SELECT matches_played, wins, losses, points 
                    FROM flight_standings WHERE team_name = ?
                """, (selected_team,))
                
                if current:
                    current = current[0]
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        matches = st.number_input("Matches", value=current[0], min_value=0)
                    with col2:
                        wins = st.number_input("Wins", value=current[1], min_value=0)
                    with col3:
                        losses = st.number_input("Losses", value=current[2], min_value=0)
                    with col4:
                        points = st.number_input("Points", value=current[3], min_value=0)
                    
                    if st.button("💾 Update Standings", use_container_width=True):
                        execute_query("""
                            UPDATE flight_standings 
                            SET matches_played = ?, wins = ?, losses = ?, points = ?,
                                updated_at = CURRENT_TIMESTAMP
                            WHERE team_name = ?
                        """, (matches, wins, losses, points, selected_team))
                        
                        log_action('admin', 'update_standings', f'Updated: {selected_team}')
                        st.success("✅ Standings updated!")
                        st.rerun()
    
    # Display standings
    render_flight_standings()

def render_admin_announcements():
    """Announcement management"""
    st.subheader("📢 Announcements Management")
    
    # Create announcement
    with st.expander("➕ Create Announcement"):
        with st.form("create_announcement"):
            title = st.text_input("Title")
            content = st.text_area("Content")
            active = st.checkbox("Active", value=True)
            
            if st.form_submit_button("📢 Create", use_container_width=True):
                if title and content:
                    execute_query("""
                        INSERT INTO announcements (title, content, active) 
                        VALUES (?, ?, ?)
                    """, (title, content, active))
                    
                    log_action('admin', 'create_announcement', f'Created: {title}')
                    st.success("✅ Announcement created!")
                    st.rerun()
                else:
                    st.error("❌ Title and content required")
    
    # List announcements
    announcements = execute_query("""
        SELECT id, title, content, active, created_at 
        FROM announcements 
        ORDER BY created_at DESC
    """)
    
    for ann in announcements:
        ann_id, title, content, active, created = ann
        
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                status = "🟢 Active" if active else "🔴 Inactive"
                st.write(f"**{title}** {status}")
                st.caption(content[:100] + "..." if len(content) > 100 else content)
                st.caption(f"Created: {format_datetime(created)}")
            
            with col2:
                toggle_text = "Deactivate" if active else "Activate"
                if st.button(f"🔄 {toggle_text}", key=f"toggle_{ann_id}"):
                    execute_query("UPDATE announcements SET active = ? WHERE id = ?", 
                                 (not active, ann_id))
                    log_action('admin', 'toggle_announcement', f'Toggled: {title}')
                    st.rerun()
            
            with col3:
                if st.button("🗑️ Delete", key=f"del_ann_{ann_id}"):
                    execute_query("DELETE FROM announcements WHERE id = ?", (ann_id,))
                    log_action('admin', 'delete_announcement', f'Deleted: {title}')
                    st.rerun()
            
            st.divider()

def render_admin_courts():
    """Enhanced court management"""
    st.subheader("🏟️ Court Management")
    
    courts = ["Court 1", "Court 2"]
    
    for court in courts:
        with st.container():
            col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
            
            with col1:
                st.markdown(f"### {court}")
                
                # Current status
                active_match = execute_query("""
                    SELECT team1, team2, started_time 
                    FROM matches 
                    WHERE court = ? AND status = 'in_progress'
                """, (court,))
                
                if active_match:
                    match = active_match[0]
                    st.error(f"🔴 OCCUPIED: {match[0]} vs {match[1]}")
                    st.caption(f"Started: {format_datetime(match[2])}")
                else:
                    completed_match = execute_query("""
                        SELECT team1, team2, completed_time 
                        FROM matches 
                        WHERE court = ? AND status = 'completed'
                        ORDER BY completed_time DESC LIMIT 1
                    """, (court,))
                    
                    if completed_match and not is_match_expired(completed_match[0][2], 10):
                        match = completed_match[0]
                        st.warning(f"🟡 SHOWING RESULT: {match[0]} vs {match[1]}")
                        st.caption(f"Completed: {format_datetime(match[2])}")
                    else:
                        st.success("🟢 AVAILABLE")
            
            with col2:
                upcoming = execute_query("""
                    SELECT COUNT(*) FROM matches 
                    WHERE court = ? AND status = 'scheduled'
                """, (court,))
                st.metric("Upcoming", upcoming[0][0] if upcoming else 0)
            
            with col3:
                if st.button(f"📊 History", key=f"history_{court}"):
                    # Show court history
                    pass
            
            with col4:
                if st.button(f"🧹 Clear", key=f"clear_{court}"):
                    if st.session_state.get(f"confirm_clear_{court}", False):
                        execute_query("""
                            DELETE FROM matches 
                            WHERE court = ? AND status IN ('completed', 'abandoned')
                        """, (court,))
                        log_action('admin', 'clear_court', f'Cleared {court}')
                        st.success(f"✅ {court} cleared!")
                        st.rerun()
                    else:
                        st.session_state[f"confirm_clear_{court}"] = True
                        st.error("Click again to confirm")
        
        st.divider()

def render_admin_audit():
    """Audit log viewer"""
    st.subheader("🔍 Audit Trail")
    
    # Filter options
    col1, col2 = st.columns(2)
    with col1:
        user_types = ['all', 'admin', 'scorer', 'system']
        selected_type = st.selectbox("User Type", user_types)
    
    with col2:
        limit = st.selectbox("Show Last", [50, 100, 200, 500], index=0)
    
    # Query logs
    if selected_type == 'all':
        logs = execute_query("""
            SELECT user_type, action, details, timestamp 
            FROM audit_log 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (limit,))
    else:
        logs = execute_query("""
            SELECT user_type, action, details, timestamp 
            FROM audit_log 
            WHERE user_type = ?
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (selected_type, limit))
    
    if logs:
        df = pd.DataFrame(logs, columns=['User', 'Action', 'Details', 'Timestamp'])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No audit logs found")

# Match management helper functions
def start_match(match_id):
    """Start a scheduled match"""
    execute_query("""
        UPDATE matches 
        SET status = 'in_progress', started_time = CURRENT_TIMESTAMP 
        WHERE id = ?
    """, (match_id,))
    log_action('admin', 'start_match', f'Started match {match_id}')

def finish_match(match_id):
    """Finish match and update standings"""
    execute_query("""
        UPDATE matches 
        SET status = 'completed', completed_time = CURRENT_TIMESTAMP 
        WHERE id = ?
    """, (match_id,))
    
    # Update standings
    match_data = execute_query("""
        SELECT team1, team2, team1_score, team2_score 
        FROM matches WHERE id = ?
    """, (match_id,))
    
    if match_data:
        team1, team2, score1, score2 = match_data[0]
        
        if score1 != score2:
            winner = team1 if score1 > score2 else team2
            loser = team2 if score1 > score2 else team1
            
            # Winner gets 2 points
            execute_query("""
                UPDATE flight_standings 
                SET matches_played = matches_played + 1, wins = wins + 1, points = points + 2,
                    updated_at = CURRENT_TIMESTAMP
                WHERE team_name = ?
            """, (winner,))
            
            # Loser gets 0 points
            execute_query("""
                UPDATE flight_standings 
                SET matches_played = matches_played + 1, losses = losses + 1,
                    updated_at = CURRENT_TIMESTAMP
                WHERE team_name = ?
            """, (loser,))
        else:
            # Draw - both get 1 point
            for team in [team1, team2]:
                execute_query("""
                    UPDATE flight_standings 
                    SET matches_played = matches_played + 1, points = points + 1,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE team_name = ?
                """, (team,))
    
    log_action('admin', 'finish_match', f'Finished match {match_id}')

def abandon_match(match_id):
    """Abandon an in-progress match"""
    execute_query("UPDATE matches SET status = 'abandoned' WHERE id = ?", (match_id,))
    log_action('admin', 'abandon_match', f'Abandoned match {match_id}')

def restart_match(match_id):
    """Restart a match"""
    execute_query("""
        UPDATE matches 
        SET status = 'scheduled', team1_score = 0, team2_score = 0, 
            started_time = NULL, completed_time = NULL 
        WHERE id = ?
    """, (match_id,))
    log_action('admin', 'restart_match', f'Restarted match {match_id}')

def update_score(match_id, score1, score2):
    """Update match scores"""
    execute_query("""
        UPDATE matches 
        SET team1_score = ?, team2_score = ? 
        WHERE id = ?
    """, (score1, score2, match_id))
    
    log_action('scorer', 'update_score', f'Match {match_id}: {score1}-{score2}')

# Utility helper functions
def get_all_teams():
    """Get all team names"""
    teams = execute_query("SELECT name FROM teams ORDER BY name")
    return [team[0] for team in teams] if teams else []

def get_team_captain(team_name):
    """Get captain name for a team"""
    result = execute_query("SELECT captain FROM teams WHERE name = ?", (team_name,))
    return result[0][0] if result else ""

if __name__ == "__main__":
    main()