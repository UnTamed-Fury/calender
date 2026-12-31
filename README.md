## Calender

**Today's Date**
Thursday, December 31, 2026 (`2026-12-31` UTC)

Day 365 of 365 | Week 53 | Leap Year: No

### Month Calender — December 2026

```text
  S   M   T   W   T   F   S
          1   2   3   4   5
  6   7   8   9  10  11  12
 13  14  15  16  17  18  19
 20  21  22  23  24  25  26
 27  28  29  30 [31]
```

> `[31]` marks today's date in UTC.

### Year Calender — 2026

#### January 2026

```text
  S   M   T   W   T   F   S
                  1   2   3
  4   5   6   7   8   9  10
 11  12  13  14  15  16  17
 18  19  20  21  22  23  24
 25  26  27  28  29  30  31
```

#### February 2026

```text
  S   M   T   W   T   F   S
  1   2   3   4   5   6   7
  8   9  10  11  12  13  14
 15  16  17  18  19  20  21
 22  23  24  25  26  27  28
```

#### March 2026

```text
  S   M   T   W   T   F   S
  1   2   3   4   5   6   7
  8   9  10  11  12  13  14
 15  16  17  18  19  20  21
 22  23  24  25  26  27  28
 29  30  31
```

#### April 2026

```text
  S   M   T   W   T   F   S
              1   2   3   4
  5   6   7   8   9  10  11
 12  13  14  15  16  17  18
 19  20  21  22  23  24  25
 26  27  28  29  30
```

#### May 2026

```text
  S   M   T   W   T   F   S
                      1   2
  3   4   5   6   7   8   9
 10  11  12  13  14  15  16
 17  18  19  20  21  22  23
 24  25  26  27  28  29  30
 31
```

#### June 2026

```text
  S   M   T   W   T   F   S
      1   2   3   4   5   6
  7   8   9  10  11  12  13
 14  15  16  17  18  19  20
 21  22  23  24  25  26  27
 28  29  30
```

#### July 2026

```text
  S   M   T   W   T   F   S
              1   2   3   4
  5   6   7   8   9  10  11
 12  13  14  15  16  17  18
 19  20  21  22  23  24  25
 26  27  28  29  30  31
```

#### August 2026

```text
  S   M   T   W   T   F   S
                          1
  2   3   4   5   6   7   8
  9  10  11  12  13  14  15
 16  17  18  19  20  21  22
 23  24  25  26  27  28  29
 30  31
```

#### September 2026

```text
  S   M   T   W   T   F   S
          1   2   3   4   5
  6   7   8   9  10  11  12
 13  14  15  16  17  18  19
 20  21  22  23  24  25  26
 27  28  29  30
```

#### October 2026

```text
  S   M   T   W   T   F   S
                  1   2   3
  4   5   6   7   8   9  10
 11  12  13  14  15  16  17
 18  19  20  21  22  23  24
 25  26  27  28  29  30  31
```

#### November 2026

```text
  S   M   T   W   T   F   S
  1   2   3   4   5   6   7
  8   9  10  11  12  13  14
 15  16  17  18  19  20  21
 22  23  24  25  26  27  28
 29  30
```

#### December 2026

```text
  S   M   T   W   T   F   S
          1   2   3   4   5
  6   7   8   9  10  11  12
 13  14  15  16  17  18  19
 20  21  22  23  24  25  26
 27  28  29  30 [31]
```

---

### Website & API

A plain HTML website (zero CSS) and JSON API are deployed via GitHub Pages:

- Website: [index.html](https://untamed-fury.github.io/calender/)
- Live Timezone Explorer: [api.html](https://untamed-fury.github.io/calender/api.html) (supports `?tz=Asia/Kolkata&year=2026&month=12`)
- Static JSON API:
  - `api/index.json` — API manifest
  - `api/today.json` — Today's UTC date, time, leap year info, and current month calendar
  - `api/month.json` — Current month calendar
  - `api/year.json` — Current full year calendar
  - `api/years/<year>.json` — Year calendars (`2024`–`2031`, including leap years)
  - `api/timezones.json` — Supported pre-generated IANA timezones
  - `api/tz/<Region>/<City>.json` — Date, time, and calendar for a specific timezone (e.g. `api/tz/Asia/Kolkata.json`)

> Note: GitHub Pages serves static files updated daily at `00:00 UTC`. For live per-second timezone-aware output in the browser, use `api.html?tz=<IANA_Timezone>`.
