# Test program for the Upcoming Date Alert microservice.
# It does NOT import the microservice. It only talks to it over HTTP.
#
# 1. Start the microservice first:   python microservice.py
# 2. Then, in a second terminal:     python test_program.py

import requests

URL = "http://localhost:5003/upcoming"

tasks = [
    {"title": "Essay", "due": "2026-11-10"},
    {"title": "Quiz 3", "due": "2026-11-11"},
    {"title": "Final project", "due": "2026-11-20"},
    {"title": "Lab 2", "due": "2026-11-05"},
    {"title": "Reading", "due": "Oct 12"},
]

# ---------- Test 1: a normal request ----------
print("TEST 1: Which tasks are due in the next 2 days?")
print("Sending request to " + URL)

# REQUEST data: send an HTTP POST with a JSON body
response = requests.post(URL, json={
    "items": tasks,
    "date_field": "due",
    "days": 2,
    "today": "2026-11-09",
})

# RECEIVE data: read the JSON in the response
data = response.json()
print("Status code: " + str(response.status_code))

print("Due soon:")
for task in data["upcoming"]:
    print("  " + task["title"] + " (due " + task["due"] + ")")

print("Overdue:")
for task in data["overdue"]:
    print("  " + task["title"] + " (due " + task["due"] + ")")

print("Skipped (date could not be read):")
for task in data["skipped"]:
    print("  " + task["title"] + " (due " + task["due"] + ")")

# ---------- Test 2: a bad request ----------
print("")
print("TEST 2: Sending a bad request (days is not a number)")
response = requests.post(URL, json={"items": tasks, "date_field": "due", "days": "two"})
data = response.json()
print("Status code: " + str(response.status_code))
print("Error message: " + data["error"])

# ---------- Test 3: additional bad request ----------
print("")
print("TEST 3: Sending a bad request (sending int as request body)")
response = requests.post(URL, json=123)
data = response.json()
print("Status code: " + str(response.status_code))
print("Error message: " + data["error"])