#!/usr/bin/env python3
"""Generate README.md, plain HTML website (zero CSS), and static JSON API.

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import calendar
import datetime as dt
import html
import json
import os
import socket
import struct
from pathlib import Path
from zoneinfo import ZoneInfo

NTP_SERVER = "pool.ntp.org"
NTP_PORT = 123
NTP_EPOCH_DELTA = 2208988800  # seconds between 1900-01-01 and 1970-01-01


def fetch_ntp_utc(
    server: str = NTP_SERVER, port: int = NTP_PORT, timeout: float = 3.0
) -> tuple[dt.datetime, str]:
    """Query an NTP server over UDP using only the Python standard library.

    Falls back to the system UTC clock if UDP/123 is unreachable or times out.
    """
    packet = b"\x1b" + 47 * b"\0"
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(timeout)
            sock.sendto(packet, (server, port))
            data, _ = sock.recvfrom(1024)
        if len(data) < 48:
            raise ValueError(f"Short NTP response: {len(data)} bytes")
        secs, frac = struct.unpack("!II", data[40:48])
        unix_ts = (secs - NTP_EPOCH_DELTA) + (frac / 2**32)
        return dt.datetime.fromtimestamp(unix_ts, tz=dt.timezone.utc), server
    except (OSError, ValueError, struct.error) as exc:
        print(f"Warning: NTP query to {server} failed ({exc}); falling back to system UTC.")
        return dt.datetime.now(dt.timezone.utc), "system_utc"

WEEK_HEADERS = ["S", "M", "T", "W", "T", "F", "S"]

POPULAR_TIMEZONES = [
    "UTC",
    "America/Los_Angeles",
    "America/Denver",
    "America/Chicago",
    "America/New_York",
    "America/Sao_Paulo",
    "Europe/London",
    "Europe/Paris",
    "Europe/Berlin",
    "Europe/Moscow",
    "Africa/Cairo",
    "Africa/Johannesburg",
    "Asia/Dubai",
    "Asia/Kolkata",
    "Asia/Bangkok",
    "Asia/Singapore",
    "Asia/Shanghai",
    "Asia/Tokyo",
    "Australia/Sydney",
    "Pacific/Auckland",
]


def is_leap_year(year: int) -> bool:
    """Standard Gregorian leap year check."""
    return calendar.isleap(year)


def days_in_year(year: int) -> int:
    return 366 if is_leap_year(year) else 365


def month_matrix(year: int, month: int) -> list[list[int | None]]:
    """Return a Sunday-first week matrix for the given year and month."""
    cal = calendar.Calendar(firstweekday=calendar.SUNDAY)
    return [
        [day if day != 0 else None for day in week]
        for week in cal.monthdayscalendar(year, month)
    ]


def format_month_text(
    year: int, month: int, highlight_day: int | None = None
) -> str:
    """Render a Sunday-first month calendar aligned with spaces."""
    header = "".join(f" {h:>2} " for h in WEEK_HEADERS).rstrip()
    lines = [header]
    for week in month_matrix(year, month):
        cells: list[str] = []
        for day in week:
            if day is None:
                cells.append("    ")
            elif highlight_day is not None and day == highlight_day:
                cells.append(f"[{day:>2}]")
            else:
                cells.append(f" {day:>2} ")
        lines.append("".join(cells).rstrip())
    return "\n".join(lines)


def build_month_payload(
    year: int, month: int, highlight_day: int | None = None
) -> dict:
    _, num_days = calendar.monthrange(year, month)
    return {
        "year": year,
        "month": month,
        "month_name": calendar.month_name[month],
        "days_in_month": num_days,
        "is_leap_year": is_leap_year(year),
        "first_weekday": "Sunday",
        "headers": WEEK_HEADERS,
        "weeks": month_matrix(year, month),
        "text": format_month_text(year, month, highlight_day=highlight_day),
    }


def build_year_payload(
    year: int, highlight_month: int | None = None, highlight_day: int | None = None
) -> dict:
    months = []
    for month in range(1, 13):
        h_day = highlight_day if highlight_month == month else None
        months.append(build_month_payload(year, month, highlight_day=h_day))
    return {
        "year": year,
        "is_leap_year": is_leap_year(year),
        "days_in_year": days_in_year(year),
        "months": months,
    }


def format_utc_offset(aware_dt: dt.datetime) -> str:
    offset = aware_dt.utcoffset()
    if offset is None:
        return "+00:00"
    total_seconds = int(offset.total_seconds())
    sign = "+" if total_seconds >= 0 else "-"
    total_seconds = abs(total_seconds)
    hours, rem = divmod(total_seconds, 3600)
    minutes, _ = divmod(rem, 60)
    return f"{sign}{hours:02d}:{minutes:02d}"


def build_timezone_payload(
    tz_name: str, now_utc: dt.datetime, time_source: str = "system_utc"
) -> dict:
    tz = ZoneInfo(tz_name)
    local_dt = now_utc.astimezone(tz)
    year = local_dt.year
    month = local_dt.month
    day = local_dt.day
    day_of_year = local_dt.timetuple().tm_yday
    iso_week = local_dt.isocalendar().week
    return {
        "timezone": tz_name,
        "time_source": time_source,
        "utc_offset": format_utc_offset(local_dt),
        "iso": local_dt.isoformat(),
        "date": local_dt.strftime("%Y-%m-%d"),
        "time": local_dt.strftime("%H:%M:%S"),
        "date_readable": local_dt.strftime("%A, %B %d, %Y"),
        "weekday": local_dt.strftime("%A"),
        "year": year,
        "month": month,
        "month_name": calendar.month_name[month],
        "day": day,
        "day_of_year": day_of_year,
        "days_in_year": days_in_year(year),
        "iso_week": iso_week,
        "is_leap_year": is_leap_year(year),
        "unix_timestamp": int(now_utc.timestamp()),
        "month_calendar": build_month_payload(year, month, highlight_day=day),
    }


def render_readme(now_utc: dt.datetime) -> str:
    year = now_utc.year
    month = now_utc.month
    day = now_utc.day
    month_name = calendar.month_name[month]
    date_readable = now_utc.strftime("%A, %B %d, %Y")
    date_iso = now_utc.strftime("%Y-%m-%d")
    day_of_year = now_utc.timetuple().tm_yday
    total_days = days_in_year(year)
    iso_week = now_utc.isocalendar().week
    leap_label = "Yes" if is_leap_year(year) else "No"

    month_block = format_month_text(year, month, highlight_day=day)

    year_sections: list[str] = []
    for m in range(1, 13):
        m_name = calendar.month_name[m]
        h_day = day if m == month else None
        m_text = format_month_text(year, m, highlight_day=h_day)
        year_sections.append(f"#### {m_name} {year}\n\n```text\n{m_text}\n```")

    year_block = "\n\n".join(year_sections)

    return f"""## Calender

**Today's Date**
{date_readable} (`{date_iso}` UTC)

Day {day_of_year} of {total_days} | Week {iso_week} | Leap Year: {leap_label}

### Month Calender — {month_name} {year}

```text
{month_block}
```

> `[{day:>2}]` marks today's date in UTC.

### Year Calender — {year}

{year_block}

---

### Website & API

A plain HTML website (zero CSS) and JSON API are deployed via GitHub Pages:

- Website: [index.html](https://untamed-fury.github.io/calender/)
- Live Timezone Explorer: [api.html](https://untamed-fury.github.io/calender/api.html) (supports `?tz=Asia/Kolkata&year={year}&month={month}`)
- Static JSON API:
  - `api/index.json` — API manifest
  - `api/today.json` — Today's UTC date, time, leap year info, and current month calendar
  - `api/month.json` — Current month calendar
  - `api/year.json` — Current full year calendar
  - `api/years/<year>.json` — Year calendars (`{year - 2}`–`{year + 5}`, including leap years)
  - `api/timezones.json` — Supported pre-generated IANA timezones
  - `api/tz/<Region>/<City>.json` — Date, time, and calendar for a specific timezone (e.g. `api/tz/Asia/Kolkata.json`)

> Note: GitHub Pages serves static files updated daily at `00:00 UTC`. For live per-second timezone-aware output in the browser, use `api.html?tz=<IANA_Timezone>`.
"""


def render_index_html(now_utc: dt.datetime) -> str:
    year = now_utc.year
    month = now_utc.month
    day = now_utc.day
    month_name = calendar.month_name[month]
    date_readable = now_utc.strftime("%A, %B %d, %Y")
    date_iso = now_utc.strftime("%Y-%m-%d")
    time_iso = now_utc.strftime("%H:%M:%S")
    day_of_year = now_utc.timetuple().tm_yday
    total_days = days_in_year(year)
    iso_week = now_utc.isocalendar().week
    leap_label = "Yes" if is_leap_year(year) else "No"

    month_text = html.escape(format_month_text(year, month, highlight_day=day))

    year_parts = []
    for m in range(1, 13):
        m_name = calendar.month_name[m]
        h_day = day if m == month else None
        m_text = html.escape(format_month_text(year, m, highlight_day=h_day))
        year_parts.append(f"<h3>{html.escape(m_name)} {year}</h3>\n<pre>{m_text}</pre>")
    year_html = "\n".join(year_parts)

    tz_links = "\n".join(
        f'<li><a href="api/tz/{html.escape(tz)}.json">{html.escape(tz)}</a></li>'
        for tz in POPULAR_TIMEZONES
    )

    year_links = "\n".join(
        f'<li><a href="api/years/{y}.json">{y}{" (leap year)" if is_leap_year(y) else ""}</a></li>'
        for y in range(year - 2, year + 6)
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Calender</title>
</head>
<body>
<h1>Calender</h1>
<p><strong>Today's Date</strong><br>
{html.escape(date_readable)} ({date_iso} {time_iso} UTC)</p>
<p>Day {day_of_year} of {total_days} | Week {iso_week} | Leap Year: {leap_label}</p>
<p><a href="api.html">Timezone &amp; Custom Calendar Explorer</a></p>

<h2>Month Calender — {html.escape(month_name)} {year}</h2>
<pre>{month_text}</pre>
<p>[{day:>2}] marks today's date in UTC.</p>

<h2>Year Calender — {year}</h2>
{year_html}

<hr>
<h2>API Endpoints</h2>
<ul>
<li><a href="api/index.json">api/index.json</a> — API index</li>
<li><a href="api/today.json">api/today.json</a> — Today's UTC date, time, and calendar</li>
<li><a href="api/month.json">api/month.json</a> — Current month calendar</li>
<li><a href="api/year.json">api/year.json</a> — Current year calendar</li>
<li><a href="api/timezones.json">api/timezones.json</a> — Pre-generated timezone list</li>
<li><a href="api.html">api.html</a> — Live timezone-based date, time &amp; calendar</li>
</ul>

<h3>Year JSON</h3>
<ul>
{year_links}
</ul>

<h3>Timezone JSON</h3>
<ul>
{tz_links}
</ul>
</body>
</html>
"""


def render_api_html(now_utc: dt.datetime) -> str:
    tz_options = "\n".join(
        f'<option value="{html.escape(tz)}">{html.escape(tz)}</option>'
        for tz in POPULAR_TIMEZONES
    )
    default_year = now_utc.year
    default_month = now_utc.month

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Calender API Explorer</title>
</head>
<body>
<h1>Calender API Explorer</h1>
<p><a href="index.html">Back to Calender</a></p>
<p>Live timezone-based date, time, month calendar, and year calendar computed in your browser using IANA timezones.</p>

<form method="GET" action="api.html">
<p>
<label for="tz">Timezone (IANA): </label>
<input id="tz" name="tz" list="tz-list" value="UTC">
<datalist id="tz-list">
{tz_options}
</datalist>
</p>
<p>
<label for="year">Year: </label>
<input id="year" name="year" type="number" min="1" max="9999" value="{default_year}">
<label for="month"> Month (1-12): </label>
<input id="month" name="month" type="number" min="1" max="12" value="{default_month}">
</p>
<p>
<label for="format">Output format: </label>
<select id="format" name="format">
<option value="text">Plain text</option>
<option value="json">JSON</option>
</select>
</p>
<p>
<button type="submit">Update</button>
</p>
</form>

<hr>
<div id="output">
<p>Enable JavaScript for live timezone calculations, or use the static JSON endpoints under <code>api/</code>.</p>
</div>

<script>
(function () {{
  var WEEK_HEADERS = ["S", "M", "T", "W", "T", "F", "S"];
  var MONTH_NAMES = [
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
  ];

  function isLeapYear(y) {{
    return (y % 4 === 0 && y % 100 !== 0) || (y % 400 === 0);
  }}

  function daysInMonth(y, m) {{
    return new Date(Date.UTC(y, m, 0)).getUTCDate();
  }}

  function daysInYear(y) {{
    return isLeapYear(y) ? 366 : 365;
  }}

  function monthMatrix(y, m) {{
    var firstDay = new Date(Date.UTC(y, m - 1, 1)).getUTCDay();
    var total = daysInMonth(y, m);
    var weeks = [];
    var week = [];
    for (var i = 0; i < firstDay; i++) week.push(null);
    for (var d = 1; d <= total; d++) {{
      week.push(d);
      if (week.length === 7) {{
        weeks.push(week);
        week = [];
      }}
    }}
    if (week.length > 0) {{
      while (week.length < 7) week.push(null);
      weeks.push(week);
    }}
    return weeks;
  }}

  function pad2(n) {{
    var s = String(n);
    return s.length < 2 ? " " + s : s;
  }}

  function formatMonthText(y, m, highlightDay) {{
    var lines = [WEEK_HEADERS.map(function (h) {{ return " " + pad2(h) + " "; }}).join("").replace(/\\s+$/, "")];
    var weeks = monthMatrix(y, m);
    for (var r = 0; r < weeks.length; r++) {{
      var row = "";
      for (var c = 0; c < 7; c++) {{
        var d = weeks[r][c];
        if (d === null) row += "    ";
        else if (highlightDay === d) row += "[" + pad2(d) + "]";
        else row += " " + pad2(d) + " ";
      }}
      lines.push(row.replace(/\\s+$/, ""));
    }}
    return lines.join("\\n");
  }}

  function getPartsInTz(date, tz) {{
    var fmt = new Intl.DateTimeFormat("en-US", {{
      timeZone: tz,
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      weekday: "long",
      hour12: false,
      timeZoneName: "shortOffset"
    }});
    var parts = fmt.formatToParts(date);
    var map = {{}};
    for (var i = 0; i < parts.length; i++) {{
      map[parts[i].type] = parts[i].value;
    }}
    if (map.hour === "24") map.hour = "00";
    return map;
  }}

  function dayOfYear(y, m, d) {{
    var start = Date.UTC(y, 0, 1);
    var current = Date.UTC(y, m - 1, d);
    return Math.floor((current - start) / 86400000) + 1;
  }}

  var params = new URLSearchParams(window.location.search);
  var tz = params.get("tz") || "UTC";
  var format = (params.get("format") || "text").toLowerCase();
  var now = new Date();
  var validTz = true;
  var p;
  try {{
    p = getPartsInTz(now, tz);
  }} catch (e) {{
    validTz = false;
    tz = "UTC";
    p = getPartsInTz(now, tz);
  }}

  var todayYear = parseInt(p.year, 10);
  var todayMonth = parseInt(p.month, 10);
  var todayDay = parseInt(p.day, 10);
  var reqYear = parseInt(params.get("year") || String(todayYear), 10);
  var reqMonth = parseInt(params.get("month") || String(todayMonth), 10);
  if (isNaN(reqYear) || reqYear < 1 || reqYear > 9999) reqYear = todayYear;
  if (isNaN(reqMonth) || reqMonth < 1 || reqMonth > 12) reqMonth = todayMonth;

  document.getElementById("tz").value = tz;
  document.getElementById("year").value = reqYear;
  document.getElementById("month").value = reqMonth;
  document.getElementById("format").value = format === "json" ? "json" : "text";

  var hDay = (reqYear === todayYear && reqMonth === todayMonth) ? todayDay : null;
  var payload = {{
    timezone: tz,
    timezone_valid: validTz,
    utc_offset: p.timeZoneName || "GMT+0",
    date: p.year + "-" + p.month + "-" + p.day,
    time: p.hour + ":" + p.minute + ":" + p.second,
    weekday: p.weekday,
    day_of_year: dayOfYear(todayYear, todayMonth, todayDay),
    days_in_year: daysInYear(todayYear),
    is_leap_year: isLeapYear(todayYear),
    unix_timestamp: Math.floor(now.getTime() / 1000),
    requested: {{
      year: reqYear,
      month: reqMonth,
      month_name: MONTH_NAMES[reqMonth],
      days_in_month: daysInMonth(reqYear, reqMonth),
      is_leap_year: isLeapYear(reqYear),
      days_in_year: daysInYear(reqYear),
      headers: WEEK_HEADERS,
      weeks: monthMatrix(reqYear, reqMonth),
      text: formatMonthText(reqYear, reqMonth, hDay)
    }}
  }};

  var out = document.getElementById("output");
  out.textContent = "";

  if (!validTz) {{
    var warn = document.createElement("p");
    warn.textContent = "Invalid timezone requested. Falling back to UTC.";
    out.appendChild(warn);
  }}

  if (format === "json") {{
    var preJson = document.createElement("pre");
    preJson.textContent = JSON.stringify(payload, null, 2);
    out.appendChild(preJson);
    return;
  }}

  var h2 = document.createElement("h2");
  h2.textContent = "Current Time (" + payload.timezone + " " + payload.utc_offset + ")";
  out.appendChild(h2);

  var info = document.createElement("p");
  info.textContent = payload.weekday + ", " + payload.date + " " + payload.time +
    " | Day " + payload.day_of_year + " of " + payload.days_in_year +
    " | Leap Year: " + (payload.is_leap_year ? "Yes" : "No");
  out.appendChild(info);

  var hm = document.createElement("h2");
  hm.textContent = "Month Calender — " + payload.requested.month_name + " " + reqYear;
  out.appendChild(hm);

  var pm = document.createElement("pre");
  pm.textContent = payload.requested.text;
  out.appendChild(pm);

  var hy = document.createElement("h2");
  hy.textContent = "Year Calender — " + reqYear + (isLeapYear(reqYear) ? " (Leap Year)" : "");
  out.appendChild(hy);

  for (var m = 1; m <= 12; m++) {{
    var h3 = document.createElement("h3");
    h3.textContent = MONTH_NAMES[m] + " " + reqYear;
    out.appendChild(h3);
    var pMonth = document.createElement("pre");
    var hd = (reqYear === todayYear && m === todayMonth) ? todayDay : null;
    pMonth.textContent = formatMonthText(reqYear, m, hd);
    out.appendChild(pMonth);
  }}
}})();
</script>
</body>
</html>
"""


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def generate(
    repo_root: Path,
    now_utc: dt.datetime,
    write_readme: bool = True,
    site_dir: Path | None = None,
    time_source: str = "system_utc",
) -> None:
    if now_utc.tzinfo is None:
        now_utc = now_utc.replace(tzinfo=dt.timezone.utc)
    else:
        now_utc = now_utc.astimezone(dt.timezone.utc)

    year = now_utc.year
    month = now_utc.month
    day = now_utc.day

    print(
        f"Generating calender for {now_utc.isoformat()} "
        f"(source={time_source}, "
        f"leap_year={is_leap_year(year)}, "
        f"month_rollover={day == 1}, "
        f"year_rollover={month == 1 and day == 1})"
    )

    if write_readme:
        repo_root.mkdir(parents=True, exist_ok=True)
        readme_path = repo_root / "README.md"
        readme_path.write_text(render_readme(now_utc), encoding="utf-8")
        print(f"Wrote {readme_path}")

    if site_dir is not None:
        site_dir.mkdir(parents=True, exist_ok=True)
        (site_dir / "index.html").write_text(
            render_index_html(now_utc), encoding="utf-8"
        )
        (site_dir / "api.html").write_text(
            render_api_html(now_utc), encoding="utf-8"
        )

        # Static JSON API
        api_dir = site_dir / "api"
        today_payload = build_timezone_payload("UTC", now_utc, time_source=time_source)
        write_json(api_dir / "today.json", today_payload)
        write_json(
            api_dir / "month.json",
            build_month_payload(year, month, highlight_day=day),
        )
        write_json(
            api_dir / "year.json",
            build_year_payload(year, highlight_month=month, highlight_day=day),
        )

        years_range = list(range(year - 2, year + 6))
        for y in years_range:
            hm = month if y == year else None
            hd = day if y == year else None
            write_json(
                api_dir / "years" / f"{y}.json",
                build_year_payload(y, highlight_month=hm, highlight_day=hd),
            )

        tz_summaries = []
        for tz_name in POPULAR_TIMEZONES:
            payload = build_timezone_payload(tz_name, now_utc, time_source=time_source)
            write_json(api_dir / "tz" / f"{tz_name}.json", payload)
            tz_summaries.append(
                {
                    "timezone": tz_name,
                    "utc_offset": payload["utc_offset"],
                    "date": payload["date"],
                    "time": payload["time"],
                    "endpoint": f"api/tz/{tz_name}.json",
                }
            )

        write_json(
            api_dir / "timezones.json",
            {
                "generated_at_utc": now_utc.isoformat(),
                "time_source": time_source,
                "count": len(tz_summaries),
                "timezones": tz_summaries,
            },
        )
        write_json(
            api_dir / "index.json",
            {
                "name": "calender",
                "generated_at_utc": now_utc.isoformat(),
                "time_source": time_source,
                "note": (
                    "Static JSON files updated daily at 00:00 UTC via GitHub Actions (time synced from pool.ntp.org). "
                    "For live per-second timezone-aware output, open api.html?tz=<IANA_TZ>&year=<YYYY>&month=<MM>&format=json"
                ),
                "endpoints": {
                    "today": "api/today.json",
                    "month": "api/month.json",
                    "year": "api/year.json",
                    "years": [f"api/years/{y}.json" for y in years_range],
                    "timezones": "api/timezones.json",
                    "timezone_pattern": "api/tz/<IANA_TZ>.json",
                    "interactive_explorer": "api.html?tz=<IANA_TZ>&year=<YYYY>&month=<MM>&format=text|json",
                },
            },
        )
        print(f"Wrote static site and API to {site_dir}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate calender README and site.")
    parser.add_argument(
        "--date",
        help="Override UTC date/datetime (ISO-8601, e.g. 2028-02-29T12:00:00Z).",
    )
    parser.add_argument(
        "--output-dir",
        default=".",
        help="Directory where README.md should be written (default: current dir).",
    )
    parser.add_argument(
        "--site-dir",
        default="_site",
        help="Directory where the GitHub Pages site and API should be written.",
    )
    parser.add_argument(
        "--skip-readme",
        action="store_true",
        help="Do not write README.md.",
    )
    parser.add_argument(
        "--skip-site",
        action="store_true",
        help="Do not build the static HTML/JSON site.",
    )
    parser.add_argument(
        "--no-ntp",
        action="store_true",
        help="Skip querying pool.ntp.org and use the local system UTC clock.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    date_str = args.date or os.environ.get("CALENDER_UTC_NOW")
    if date_str:
        parsed = dt.datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        now_utc = (
            parsed.replace(tzinfo=dt.timezone.utc)
            if parsed.tzinfo is None
            else parsed.astimezone(dt.timezone.utc)
        )
        time_source = "override"
    elif args.no_ntp:
        now_utc = dt.datetime.now(dt.timezone.utc)
        time_source = "system_utc"
    else:
        now_utc, time_source = fetch_ntp_utc()

    repo_root = Path(args.output_dir).resolve()
    site_dir = None if args.skip_site else Path(args.site_dir).resolve()
    generate(
        repo_root=repo_root,
        now_utc=now_utc,
        write_readme=not args.skip_readme,
        site_dir=site_dir,
        time_source=time_source,
    )


if __name__ == "__main__":
    main()
