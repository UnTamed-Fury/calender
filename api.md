# Calender API Guide

Base URL:

```text
https://untamed-fury.github.io/calender/
```

> **Note:** GitHub Pages hosts static files, so the JSON endpoints under `api/` are regenerated daily at `00:00 UTC` via GitHub Actions using **`pool.ntp.org`** (with automatic fallback to the runner's system UTC clock if UDP port 123 is blocked). For live, per-second calculations in any IANA timezone, use the interactive [`api.html`](https://untamed-fury.github.io/calender/api.html) page (browsers cannot send raw UDP/NTP packets, so `api.html` uses the visitor's device clock).

---

## Static JSON Endpoints

| Endpoint | Description |
| --- | --- |
| `api/index.json` | Manifest listing all available endpoints and the current UTC generation timestamp |
| `api/today.json` | Today's UTC date, time, weekday, day of year, ISO week, leap year status, and current month calendar |
| `api/month.json` | Current UTC month calendar (`headers`, `weeks` matrix, and aligned plain-text `text`) |
| `api/year.json` | Current UTC full year calendar (all 12 months + leap year info) |
| `api/years/<year>.json` | Full year calendar for `<year>` (range: `current_year - 2` to `current_year + 5`, including leap years) |
| `api/timezones.json` | Summary list of all pre-generated IANA timezones, their UTC offsets, dates, and endpoint paths |
| `api/tz/<IANA_TZ>.json` | Date, time, UTC offset, leap year status, and month calendar for a specific timezone |

### Pre-generated Timezones (`api/tz/<IANA_TZ>.json`)

- `UTC`
- `America/Los_Angeles`
- `America/Denver`
- `America/Chicago`
- `America/New_York`
- `America/Sao_Paulo`
- `Europe/London`
- `Europe/Paris`
- `Europe/Berlin`
- `Europe/Moscow`
- `Africa/Cairo`
- `Africa/Johannesburg`
- `Asia/Dubai`
- `Asia/Kolkata`
- `Asia/Bangkok`
- `Asia/Singapore`
- `Asia/Shanghai`
- `Asia/Tokyo`
- `Australia/Sydney`
- `Pacific/Auckland`

---

## Usage Examples

### cURL

```bash
# Today's UTC date, time, and month calendar
curl https://untamed-fury.github.io/calender/api/today.json

# Current month calendar only
curl https://untamed-fury.github.io/calender/api/month.json

# Current full year calendar
curl https://untamed-fury.github.io/calender/api/year.json

# Specific year (e.g. leap year 2028)
curl https://untamed-fury.github.io/calender/api/years/2028.json

# Specific timezone (e.g. Asia/Kolkata)
curl https://untamed-fury.github.io/calender/api/tz/Asia/Kolkata.json

# List all supported pre-generated timezones
curl https://untamed-fury.github.io/calender/api/timezones.json
```

### JavaScript (`fetch`)

```javascript
const res = await fetch("https://untamed-fury.github.io/calender/api/tz/Asia/Kolkata.json");
const data = await res.json();

console.log(`${data.date} ${data.time} (${data.timezone} ${data.utc_offset})`);
console.log(data.month_calendar.text);
```

### Python (`urllib`)

```python
import json
import urllib.request

url = "https://untamed-fury.github.io/calender/api/today.json"
with urllib.request.urlopen(url) as resp:
    data = json.load(resp)

print(data["date_readable"], f"(Leap year: {data['is_leap_year']})")
print(data["month_calendar"]["text"])
```

---

## Live Timezone Explorer (`api.html`)

For any IANA timezone (not just the 20 pre-generated ones) and any year/month, open `api.html` with query parameters:

```text
https://untamed-fury.github.io/calender/api.html?tz=Asia/Kolkata&year=2028&month=2&format=json
```

| Parameter | Default | Description |
| --- | --- | --- |
| `tz` | `UTC` | Any valid IANA timezone name (e.g. `Asia/Tokyo`, `Europe/London`, `America/New_York`). Falls back to `UTC` if invalid. |
| `year` | Current year (in `tz`) | Year between `1` and `9999`. |
| `month` | Current month (in `tz`) | Month between `1` and `12`. |
| `format` | `text` | `text` for plain HTML output or `json` for formatted JSON inside `<pre>`. |

---

## Sample Response (`api/today.json` / `api/tz/<IANA_TZ>.json`)

```json
{
  "timezone": "UTC",
  "time_source": "pool.ntp.org",
  "utc_offset": "+00:00",
  "iso": "2026-12-29T20:56:19.122282+00:00",
  "date": "2026-12-29",
  "time": "20:56:19",
  "date_readable": "Tuesday, December 29, 2026",
  "weekday": "Tuesday",
  "year": 2026,
  "month": 12,
  "month_name": "December",
  "day": 29,
  "day_of_year": 363,
  "days_in_year": 365,
  "iso_week": 53,
  "is_leap_year": false,
  "unix_timestamp": 1798577779,
  "month_calendar": {
    "year": 2026,
    "month": 12,
    "month_name": "December",
    "days_in_month": 31,
    "is_leap_year": false,
    "first_weekday": "Sunday",
    "headers": ["S", "M", "T", "W", "T", "F", "S"],
    "weeks": [
      [null, null, 1, 2, 3, 4, 5],
      [6, 7, 8, 9, 10, 11, 12],
      [13, 14, 15, 16, 17, 18, 19],
      [20, 21, 22, 23, 24, 25, 26],
      [27, 28, 29, 30, 31, null, null]
    ],
    "text": "  S   M   T   W   T   F   S\n          1   2   3   4   5\n  6   7   8   9  10  11  12\n 13  14  15  16  17  18  19\n 20  21  22  23  24  25  26\n 27  28 [29] 30  31"
  }
}
```
