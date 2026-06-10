import json
import os
from datetime import datetime

AUDIT_LOG_FILE = "audit_logs/activity_log.json"

def log_activity(username, action, details, status="success"):
    """
    Log user activities to JSON file
    
    Parameters:
    - username: Who did the action
    - action: What action (login, encrypt, share, import, decrypt)
    - details: Additional info (file name, receiver, etc.)
    - status: success or failed
    """
    os.makedirs("audit_logs", exist_ok=True)
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "username": username,
        "action": action,
        "details": details,
        "status": status
    }
    
    # Read existing logs
    logs = []
    if os.path.exists(AUDIT_LOG_FILE):
        with open(AUDIT_LOG_FILE, "r") as f:
            logs = json.load(f)
    
    # Add new log
    logs.append(log_entry)
    
    # Write back
    with open(AUDIT_LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2)
    
    return True

def get_all_logs():
    """Retrieve all audit logs"""
    if not os.path.exists(AUDIT_LOG_FILE):
        return []
    with open(AUDIT_LOG_FILE, "r") as f:
        return json.load(f)

def get_user_logs(username):
    """Get logs for specific user"""
    all_logs = get_all_logs()
    return [log for log in all_logs if log["username"] == username]

def get_logs_by_action(action):
    """Get logs by action type"""
    all_logs = get_all_logs()
    return [log for log in all_logs if log["action"] == action]

def get_transfer_history():
    """Get file transfer history (encrypt + import actions)"""
    all_logs = get_all_logs()
    transfers = [log for log in all_logs if log["action"] in ["encrypt", "decrypt"]]
    return sorted(transfers, key=lambda x: x["timestamp"], reverse=True)
