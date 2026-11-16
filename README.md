# Upcoming Date Alert Microservice

**Team:** Toby Stanley Jr. and Kevin Hoang (CS361, Group 15)

## What it does
Send this microservice a list of items that each have a date (like tasks with due dates). It sends back three lists:

- **upcoming**: items due today or within the next `days` days, soonest first
- **overdue**: items whose date has already passed, oldest first
- **skipped**: items whose date is missing or not in `YYYY-MM-DD` format

## Communication contract

| | |
|---|---|
| **Communication pipe** | REST API over HTTP, JSON |
| **URL** | `http://localhost:5003/upcoming` |
| **Method** | `POST` |

### How to run it
```
pip install flask requests
python microservice.py
```
Leave it running. Your program can now send requests to it.

### How to REQUEST data
Send an HTTP **POST** request to `http://localhost:5003/upcoming` with a JSON body:

| Parameter | Type | Required? | Description |
|---|---|---|---|
| `items` | list of JSON objects | Yes | The items to check. Each item can have any fields. |
| `date_field` | string | Yes | The name of the field that holds the date, e.g. `"due"`. Dates must be `YYYY-MM-DD`. |
| `days` | whole number | No (default `2`) | How many days ahead counts as "upcoming". |
| `today` | string `YYYY-MM-DD` | No (default: the computer's date) | The date to count from. Useful for testing. |

**Example request (Python):**
```python
import requests

tasks = [{"title": "Essay", "due": "2026-11-10"},
         {"title": "Lab 2", "due": "2026-11-05"}]

response = requests.post("http://localhost:5003/upcoming",
    json={"items": tasks, "date_field": "due", "days": 2, "today": "2026-11-09"})
```

### How to RECEIVE data
The microservice answers the same request with an HTTP response that has a JSON body.

**Success (status 200):**
```json
{
  "upcoming": [{"title": "Essay", "due": "2026-11-10"}],
  "overdue":  [{"title": "Lab 2", "due": "2026-11-05"}],
  "skipped":  []
}
```
Each list holds the original item objects, unchanged.

**Error (status 400):** the request was missing something or had a wrong value. The message names the field and gives an example:
```json
{"error": "days must be a whole number of 0 or more, like 2."}
```

**Example of receiving the data (Python):**
```python
data = response.json()

if response.status_code == 200:
    for task in data["upcoming"]:
        print("Due soon:", task["title"], task["due"])
    for task in data["overdue"]:
        print("Overdue:", task["title"], task["due"])
else:
    print("Error:", data["error"])
```

## UML sequence diagram

```mermaid
sequenceDiagram
    participant P as Program making a request
    participant M as Upcoming Date Alert microservice (localhost:5003)

    Note over M: microservice.py is already running and listening on port 5003
    P->>M: HTTP POST /upcoming with JSON body (items, date_field, days, today)
    activate M
    M->>M: get_upcoming() reads the JSON body
    M->>M: check_request(data)
    alt request is not valid
        M->>M: make_error(message)
        M-->>P: HTTP 400 {"error": "message"}
    else request is valid
        M->>M: sort_items(items, date_field, days, today)
        M-->>P: HTTP 200 {"upcoming": [...], "overdue": [...], "skipped": [...]}
    end
    deactivate M
    P->>P: response.json() and use the lists
    Note over P,M: The program and the microservice never import or call each other's code. They only talk over HTTP.
```

## Test program
`test_program.py` shows a full request and response. Start the microservice first, then in a second terminal:
```
python test_program.py
```
