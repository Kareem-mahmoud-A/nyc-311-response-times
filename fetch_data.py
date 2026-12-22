"""
fetch_data.py - download one week of New York City 311 service requests.

Where the data comes from
-------------------------
NYC Open Data, "311 Service Requests from 2010 to Present" (dataset erm2-nwe9),
served by the Socrata API: https://data.cityofnewyork.us/resource/erm2-nwe9.json
Public domain, no key needed.

The window: requests created between 6 and 12 January 2025 (one full week).
That is about 50,000 requests - enough to compare complaint types and boroughs,
small enough to keep in a repository.

Run:  python fetch_data.py
Out:  data/requests_jan2025.csv
"""
import csv
import json
import os
import urllib.parse
import urllib.request

API = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"
START = "2025-01-06T00:00:00"
END = "2025-01-12T23:59:59"
OUT = os.path.join("data", "requests_jan2025.csv")
PAGE = 50000


def fetch_page(offset):
    params = {
        "$select": "unique_key,created_date,closed_date,complaint_type,borough,agency,status",
        "$where": f"created_date between '{START}' and '{END}'",
        "$order": "created_date",
        "$limit": PAGE,
        "$offset": offset,
    }
    url = API + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": "nyc311-project/1.0"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)


def main():
    rows = []
    offset = 0
    while True:
        page = fetch_page(offset)
        rows.extend(page)
        print(f"fetched {len(rows)} rows")
        if len(page) < PAGE:
            break
        offset += PAGE

    os.makedirs("data", exist_ok=True)
    fields = ["unique_key", "created_date", "closed_date", "complaint_type", "borough", "agency", "status"]
    with open(OUT, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    print(f"wrote {len(rows)} requests to {OUT}")


if __name__ == "__main__":
    main()
