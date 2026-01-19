import requests
import json
import logging
import os
import random
from datetime import datetime, timedelta

# ---------------- CONFIG ----------------
BASE_URL = "http://192.168.1.240:8002/api"
USERNAME = "albert"
PASSWORD = "albert123"

# ---------------- LOG SETUP ----------------
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

LOG_FILE = f"{LOG_DIR}/rim_api_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

def log(msg):
    print(msg)
    logging.info(msg)

# ---------------- UTIL FUNCTIONS ----------------

def random_schedule_datetime():
    """
    Generate random future date and time
    """
    future_time = datetime.now() + timedelta(
        days=random.randint(1, 5),
        minutes=random.randint(5, 180)
    )
    return (
        future_time.strftime("%Y-%m-%d"),
        future_time.strftime("%H:%M")
    )

# ---------------- API FUNCTIONS ----------------

def login():
    url = f"{BASE_URL}/accounts/login/"
    payload = {"login": USERNAME, "password": PASSWORD}
    log(f"LOGIN → {payload}")

    r = requests.post(url, json=payload)
    log(f"RESPONSE {r.status_code}: {r.text}")

    assert r.status_code == 200
    data = r.json()
    return data["access"], data["refresh"]

def refresh_access(refresh_token):
    url = f"{BASE_URL}/accounts/token/refresh/"
    payload = {"refresh": refresh_token}

    log("REFRESH TOKEN")
    r = requests.post(url, json=payload)
    log(f"RESPONSE {r.status_code}: {r.text}")

    assert r.status_code == 200
    return r.json()["access"]

def create_schedule(token):
    date, time = random_schedule_datetime()

    url = f"{BASE_URL}/schedule/create/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "location": f"Test-{random.randint(100,999)}",
        "scheduled_date": date,
        "scheduled_time": time
    }

    log(f"CREATE SCHEDULE → {payload}")
    r = requests.post(url, headers=headers, json=payload)
    log(f"RESPONSE {r.status_code}: {r.text}")

    assert r.status_code in [200, 201]
    return r.json()["data"]["id"]

def create_immediate_schedule(token):
    url = f"{BASE_URL}/schedule/create-immediately/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"location": f"Immediate-{random.randint(100,999)}"}

    log("CREATE IMMEDIATE SCHEDULE")
    r = requests.post(url, headers=headers, json=payload)
    log(f"RESPONSE {r.status_code}: {r.text}")

    assert r.status_code in [200, 201]

def get_inspections(token, schedule_id):
    url = f"{BASE_URL}/schedule/{schedule_id}/inspections/"
    headers = {"Authorization": f"Bearer {token}"}

    log(f"GET INSPECTIONS FOR SCHEDULE {schedule_id}")
    r = requests.get(url, headers=headers)
    log(f"RESPONSE {r.status_code}")

    assert r.status_code == 200
    return r.json()

def get_all_inspections(token):
    url = f"{BASE_URL}/inspections/"
    headers = {"Authorization": f"Bearer {token}"}

    log("GET ALL INSPECTIONS")
    r = requests.get(url, headers=headers)
    log(f"RESPONSE {r.status_code}")

    assert r.status_code == 200
    return r.json()

# ---------------- MAIN TEST FLOW ----------------

def run_all_tests():
    log("====== START RIM INSPECTION API TEST ======")

    access, refresh = login()
    access = refresh_access(refresh)

    schedule_id = create_schedule(access)
    create_immediate_schedule(access)

    inspections = get_inspections(access, schedule_id)
    log(f"INSPECTIONS COUNT: {len(inspections)}")

    all_inspections = get_all_inspections(access)
    log(f"TOTAL INSPECTIONS: {len(all_inspections)}")

    log("====== ALL API TESTS PASSED SUCCESSFULLY ======")

# ---------------- RUN ----------------
if __name__ == "__main__":
    run_all_tests()
    print(f"\n✅ Tests completed. Logs saved in {LOG_FILE}")
