# Upcoming Date Alert Microservice
# Receives a list of dated items and sends back which ones are due soon,
# which ones are overdue, and which ones have a date that could not be read.
#
# Communication pipe: REST API (HTTP) on localhost, port 5003, using JSON.
# Run it with:  python microservice.py

from datetime import datetime, date, timedelta
from flask import Flask, request, jsonify

app = Flask(__name__)
PORT = 5003


def make_error(message):
    """Send back an error message with HTTP status 400."""
    print("Sent error: " + message)
    return jsonify({"error": message}), 400


def read_date(text):
    """Turn a YYYY-MM-DD string into a date. Returns None if it is not a valid date."""
    try:
        return datetime.strptime(str(text), "%Y-%m-%d").date()
    except ValueError:
        return None


def check_request(data):
    """Check the request. Returns an error message, or an empty string if everything is OK."""
    if data is None or not isinstance(data, dict):
        return 'The request body must be JSON, like {"items": [...], "date_field": "due"}.'
    if "items" not in data or not isinstance(data["items"], list):
        return 'items is required and must be a list, like [{"title": "Essay", "due": "2026-11-20"}].'
    for item in data["items"]:
        if not isinstance(item, dict):
            return 'Every item in items must be a JSON object, like {"title": "Essay", "due": "2026-11-20"}.'
    if "date_field" not in data or not isinstance(data["date_field"], str) or data["date_field"] == "":
        return 'date_field is required and must be a field name, like "due".'
    if "days" in data:
        days = data["days"]
        if isinstance(days, bool) or not isinstance(days, int) or days < 0:
            return "days must be a whole number of 0 or more, like 2."
    if "today" in data and read_date(data["today"]) is None:
        return "today must be a date in YYYY-MM-DD format, like 2026-11-09."
    return ""


def sort_key(pair):
    """Used to sort [date, item] pairs by their date."""
    return pair[0]


def sort_items(items, date_field, days, today):
    """Split the items into upcoming, overdue, and skipped lists."""
    last_day = today + timedelta(days=days)
    upcoming_pairs = []
    overdue_pairs = []
    skipped = []

    for item in items:
        due = None
        if date_field in item:
            due = read_date(item[date_field])
        if due is None:
            skipped.append(item)
        elif due < today:
            overdue_pairs.append([due, item])
        elif due <= last_day:
            upcoming_pairs.append([due, item])

    upcoming_pairs.sort(key=sort_key)
    overdue_pairs.sort(key=sort_key)

    upcoming = []
    for pair in upcoming_pairs:
        upcoming.append(pair[1])
    overdue = []
    for pair in overdue_pairs:
        overdue.append(pair[1])

    return {"upcoming": upcoming, "overdue": overdue, "skipped": skipped}


@app.route("/upcoming", methods=["POST"])
def get_upcoming():
    """Handle a request: read the JSON, check it, and send back the three lists."""
    data = request.get_json(silent=True)
    print("Received request at /upcoming")

    error = check_request(data)
    if error != "":
        return make_error(error)

    days = 2
    if "days" in data:
        days = data["days"]

    today = date.today()
    if "today" in data:
        today = read_date(data["today"])

    result = sort_items(data["items"], data["date_field"], days, today)
    print("Sent " + str(len(result["upcoming"])) + " upcoming, "
          + str(len(result["overdue"])) + " overdue, "
          + str(len(result["skipped"])) + " skipped")
    return jsonify(result), 200


if __name__ == "__main__":
    print("Upcoming Date Alert microservice running on http://localhost:" + str(PORT))
    app.run(host="localhost", port=PORT)
