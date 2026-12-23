# New York 311: how long does the city take to close a complaint?

One week of New York City 311 service requests, used to answer an operations question:
**where does the wait come from - the volume of complaints, or a handful of slow types?**

![Median days to close, by complaint type.](outputs/median_days_by_type.png)

*Median days to close, by complaint type.*

## The short answer

Volume is not the problem. A few complaint types carry almost all of the wait.

- **94,801 requests** were created between 6 and 12 January 2025, and **99.5%** were
  closed by the time the data was pulled. The median request closes in **half a day**.
- The ten most common types behave completely differently. **Illegal Parking** has a
  median of **0.1 days** (9,952 requests). **Unsanitary Condition** has a median of
  **19.5 days**, and one request in ten took longer than **111 days** (2,448 requests).
- Borough medians: **Manhattan 2.0 days**, Brooklyn 0.4, the Bronx 0.36, Staten Island
  0.23, Queens 0.19. Manhattan is the slowest despite not being the busiest - the Bronx
  takes nearly four times as many requests as Manhattan and closes them five times faster.

So the useful question for a city manager is not "how do we handle more requests" but
"what is different about the slow types, and why does the same complaint take longer in
one borough than another".

## The data

- **Source:** [NYC Open Data, 311 Service Requests from 2010 to Present](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9),
  public domain, queried through the Socrata API (no key needed).
- **Window:** requests created between 6 and 12 January 2025 - one full week, 94,801 rows.
- **Fields kept:** request id, created date, closed date, complaint type, borough, agency,
  status.
- **Included in the repo:** `data/requests_jan2025.csv`, so the analysis runs without
  hitting the API.

## How to run it

```
pip install -r requirements.txt
python analysis.py
```

That prints the numbers and writes the charts and CSVs into `outputs/`.

To download the week again from the API (optional, the CSV is already here):

```
python fetch_data.py
```

## What each file does

| File | What it does |
|---|---|
| `fetch_data.py` | Pages through the Socrata API for the week and writes the CSV. |
| `data/requests_jan2025.csv` | The data: one row per request. |
| `analysis.py` | Wait time per complaint type and per borough, the charts and the summary. |
| `outputs/by_complaint.csv` | Requests, closed share, median, mean and 90th percentile per type. |
| `outputs/by_borough.csv` | The same per borough. |
| `outputs/*.png` | Median days by type, the wait distribution for the most common type, median days by borough. |

## Method

1. Read the CSV and compute the wait as closed date minus created date, in days. Requests
   still open, or with a closed date before the created date, are left out of the wait
   calculations (they are still counted in the volume).
2. Keep the ten most common complaint types, so the comparison is between types with
   enough volume to mean something.
3. For each type and each borough, report the median (what a typical person experiences),
   the mean, and the 90th percentile (what the unlucky tenth experience). Reporting only
   the mean would hide the long tail.

## Caveats

- One week in January. Heat and noise complaints are seasonal, so this is a winter picture,
  not the year.
- "Closed" is the city's own status. A closed request is not proof the problem was fixed.
- Some types are work orders and others are referrals to another agency; comparing a
  referral to a repair is part of what the numbers are showing, not a flaw to smooth away.
- Borough here is the borough recorded on the request, not necessarily where the work
  happened.

## Notes

- The code is plain: group-bys, quantiles and three charts, with comments where the
  reasoning is not obvious.
- Charts are written to files rather than shown on screen, so the script runs on a machine
  with no display.
