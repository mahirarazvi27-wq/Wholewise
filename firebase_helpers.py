
import requests
import streamlit as st

API_KEY = st.secrets["FIREBASE_API_KEY"]
PROJECT_ID = st.secrets["FIREBASE_PROJECT_ID"]

def firebase_auth(action, email, password):
    endpoints = {
        "signup": "signUp",
        "login": "signInWithPassword"
    }

    url = (
        "https://identitytoolkit.googleapis.com/v1/"
        f"accounts:{endpoints[action]}?key={API_KEY}"
    )

    response = requests.post(
        url,
        json={
            "email": email,
            "password": password,
            "returnSecureToken": True
        },
        timeout=20
    )

    result = response.json()

    if response.status_code != 200:
        message = result.get("error", {}).get("message", "Unknown error")
        raise Exception(message)

    return {
        "uid": result["localId"],
        "email": result["email"],
        "id_token": result["idToken"],
        "refresh_token": result["refreshToken"]
    }


import uuid
from datetime import datetime, timezone

def save_checkin(user, data, reflection="", ai_reflection=""):
    uid = user["uid"]
    token = user["id_token"]
    document_id = str(uuid.uuid4())

    rows = []
    for _, row in data.iterrows():
        rows.append({
            "mapValue": {
                "fields": {
                    "lifeArea": {"stringValue": str(row["Life Area"])},
                    "hours": {"doubleValue": float(row["Hours"])},
                    "importance": {"integerValue": str(int(row["Importance"]))}
                }
            }
        })

    payload = {
        "fields": {
            "createdAt": {
                "timestampValue": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
            },
            "weeklyData": {"arrayValue": {"values": rows}},
            "reflection": {"stringValue": str(reflection)},
            "aiReflection": {"stringValue": str(ai_reflection)}
        }
    }

    url = (
        f"https://firestore.googleapis.com/v1/projects/"
        f"{PROJECT_ID}/databases/(default)/documents/"
        f"users/{uid}/checkins?documentId={document_id}"
    )

    response = requests.post(
        url,
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
        timeout=20
    )

    if response.status_code not in (200, 201):
        raise Exception(f"Firestore save failed: {response.status_code}")

    return document_id


def load_checkins(user):
    uid = user["uid"]
    token = user["id_token"]

    url = (
        f"https://firestore.googleapis.com/v1/projects/"
        f"{PROJECT_ID}/databases/(default)/documents/"
        f"users/{uid}/checkins"
    )

    response = requests.get(
        url,
        headers={"Authorization": f"Bearer {token}"},
        timeout=20
    )

    if response.status_code != 200:
        raise Exception(f"Firestore load failed: {response.status_code}")

    return response.json().get("documents", [])


def update_checkin(user, document_id, reflection="", ai_reflection=""):
    uid = user["uid"]
    token = user["id_token"]

    url = (
        f"https://firestore.googleapis.com/v1/projects/"
        f"{PROJECT_ID}/databases/(default)/documents/"
        f"users/{uid}/checkins/{document_id}"
        "?updateMask.fieldPaths=reflection"
        "&updateMask.fieldPaths=aiReflection"
    )

    payload = {
        "fields": {
            "reflection": {"stringValue": str(reflection)},
            "aiReflection": {"stringValue": str(ai_reflection)}
        }
    }

    response = requests.patch(
        url,
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
        timeout=20
    )

    if response.status_code != 200:
        raise Exception(
            f"Firestore update failed: {response.status_code}"
        )

    return True


import uuid
from datetime import datetime, timezone


def save_daily_activity(user, activity_name, duration, category, activity_date):

    uid = user["uid"]
    token = user["id_token"]
    document_id = str(uuid.uuid4())

    payload = {
        "fields": {
            "activityName": {"stringValue": str(activity_name)},
            "duration": {"doubleValue": float(duration)},
            "category": {"stringValue": str(category)},
            "activityDate": {"stringValue": str(activity_date)},
            "createdAt": {
                "timestampValue": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
            }
        }
    }

    url = (
        f"https://firestore.googleapis.com/v1/projects/"
        f"{PROJECT_ID}/databases/(default)/documents/"
        f"users/{uid}/dailyActivities?documentId={document_id}"
    )

    response = requests.post(
        url,
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
        timeout=20
    )

    if response.status_code not in (200, 201):
        raise Exception(f"Daily activity save failed: {response.text}")

    return document_id


def load_daily_activities(user):

    uid = user["uid"]
    token = user["id_token"]

    url = (
        f"https://firestore.googleapis.com/v1/projects/"
        f"{PROJECT_ID}/databases/(default)/documents/"
        f"users/{uid}/dailyActivities"
    )

    response = requests.get(
        url,
        headers={"Authorization": f"Bearer {token}"},
        timeout=20
    )

    if response.status_code != 200:
        raise Exception(f"Daily activity load failed: {response.text}")

    return response.json().get("documents", [])
