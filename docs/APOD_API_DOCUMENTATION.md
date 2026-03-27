# NASA APOD API Documentation

This document focuses on the NASA Astronomy Picture of the Day API used by this project.

It answers four practical questions first:

1. Is the NASA image the raw image?
2. How many APOD items exist, and can you get an ID for them?
3. What are the minimum and maximum dates currently available?
4. What else can you get from the API besides images?

The research in this file is based on:

- The NASA Open APIs portal: <https://api.nasa.gov/assets/html/overview.html>
- NASA API authentication and rate limit docs: <https://api.nasa.gov/assets/html/authentication.html>
- NASA's APOD API service repository and docs: <https://github.com/nasa/apod-api>
- The official APOD archive page: <https://apod.nasa.gov/apod/archivepixFull.html>
- The official APOD permissions page: <https://apod.nasa.gov/apod/fap/lib/about_apod.180729.html>
- Live API probes run from this repo on 2026-03-28 without downloading the underlying media assets

## Direct Answers

### 1. Is the NASA image the raw image?

Yes, in practical terms.

For APOD entries where `media_type` is `image`, the API returns:

- `url`: the standard-resolution APOD asset URL
- `hdurl`: the higher-resolution APOD asset URL, when one exists

If you want the original APOD image and do not want any local cropping, watermarking, or post-processing, use the API metadata only and treat `hdurl` as the preferred raw asset URL when present. Fall back to `url` only when `hdurl` is missing.

In this repo:

- `data/nasa_images` is intended for raw APOD downloads
- `data/instagram_ready` contains processed square images

If you only want raw APOD assets, you do not need the processing step at all.

### 2. How many APOD items exist, and can you get an ID?

There is no official numeric `id` field in the APOD API.

The stable identifier you should use is the `date` field.

For your own database, the safest key is:

- primary key: `date`
- optional de-duplication or versioning key: `date + url` or `date + hdurl`

As of the live probe on 2026-03-28:

- Earliest valid APOD date: `1995-06-16`
- Latest valid APOD date: `2026-03-27`
- Calendar span between those dates: `11,243` possible dates

However, the API does not actually contain a retrievable entry for every date in that span.

Dates I verified as missing from range responses:

- `1995-06-17`
- `1995-06-18`
- `1995-06-19`
- `2020-06-10`
- `2026-03-12`

That gives a current reachable archive size of `11,238` APOD records.

Important caveat:

- This `11,238` figure is based on live enumeration and exact missing-date checks.
- NASA does not publish an official built-in "total APOD count" endpoint.
- Some range queries also return `500` errors for large windows, so this count should be treated as a live operational count, not a NASA-published contract.

### 3. What are the minimum and maximum timestamps currently available?

The APOD API uses day-level dates, not full timestamps.

Current observed bounds:

- Minimum valid date: `1995-06-16`
- Maximum valid date: `2026-03-27`

Live probe result:

- Requesting `date=2026-03-28` returned `400`
- The API error message said: date must be between `Jun 16, 1995` and `Mar 27, 2026`

So the practical answer is:

- There is no time-of-day timestamp exposed in the APOD response schema
- The archive key is a daily `YYYY-MM-DD` date
- The current min/max dates are `1995-06-16` and `2026-03-27`

### 4. What else can you get besides images?

A lot of useful metadata, and not only images.

The APOD API can return:

- image entries
- video entries
- rare edge-case entries with `media_type: "other"`
- title
- explanation text
- copyright holder, when provided
- raw asset URL
- high-resolution asset URL for images
- video thumbnail URL when `thumbs=true` and the service can provide one
- service version
- random samples of APOD entries using `count`
- date-range metadata catalogues using `start_date` and `end_date`

That means you can build a complete local APOD metadata index without downloading any media files at all.

## Archive Reality: What I Verified Live

### Current date bounds

On 2026-03-28, the live API behaved as follows:

- no `date` parameter returned the latest entry for `2026-03-27`
- `date=2026-03-27` returned `200`
- `date=2026-03-28` returned `400`

### Media breakdown

I ran a year-by-year live sweep and observed the following archive composition when using range queries with `thumbs=true`:

- `10,820` image records
- `392` video records
- `25` records with `media_type: "other"`
- `11,237` total returned records in that specific sweep

That sweep is useful, but it is not the canonical total, because `thumbs=true` appears to affect range-query behavior for at least some video years.

Most likely interpretation:

- canonical reachable APOD entries: `11,238`
- likely media breakdown: about `10,820` images, about `393` videos, and `25` `other` entries

This last line is an inference from live results, not a NASA-published number.

Why I am labeling it as an inference:

- the public APOD API is operationally inconsistent on some large range queries
- multi-year windows often returned `500`
- adding `thumbs=true` changed at least one yearly count in my testing

### Rare `media_type: "other"` responses

The repo documentation describes `media_type` as `image` or `video`, but live APOD data also includes rare `other` values.

Examples observed in live probes:

- `2006-05-29` - `The NASA Television Channel`
- `2007-05-22` - `Orange Sun Oozing`
- `2008-12-31` - `The Sky in Motion`
- `2009-06-29` - `Kaguya Spacecraft Crashes into the Moon`
- `2010-05-10` - `Large Eruptive Prominence Movie from SDO`

Practical implication:

- Do not hard-code your parser to only accept `image` and `video`
- Treat unknown media types as metadata-only items until you inspect the URL

### Reliability notes

The NASA APOD service repository itself explicitly warns that the public service can be unreliable and suggests standing up your own instance if you need stronger reliability.

My live probes confirmed that warning:

- large range queries can return `500`
- optional flags such as `thumbs=true` can change results
- the archive has a few missing dates inside the min/max span

If you want a complete, durable catalogue, prefer:

1. enumerating by small date windows or one day at a time
2. storing metadata locally
3. not relying on large historical range calls as a single-shot source of truth

## No-Download Metadata Strategy

If your goal is "know what exists" without downloading the images, you only need to store metadata fields like:

- `date`
- `media_type`
- `title`
- `url`
- `hdurl`
- `explanation`
- `copyright`

That gives you:

- the archive catalogue
- the raw image URLs
- enough data to decide later what to download

You do not need to fetch the binary image bytes at this stage.

Recommended metadata schema for your own database:

| Field | Purpose |
| --- | --- |
| `date` | Primary key for APOD item |
| `media_type` | `image`, `video`, or unexpected values like `other` |
| `title` | Human-readable title |
| `url` | Standard asset or video URL |
| `hdurl` | Preferred raw image URL when available |
| `thumbnail_url` | Video preview if requested with `thumbs=true` |
| `explanation` | Long-form APOD description |
| `copyright` | Rights holder if present |
| `service_version` | Service version, usually `v1` |

## Endpoint

APOD has one main public endpoint:

```text
GET https://api.nasa.gov/planetary/apod
```

## Query Parameters

Documented parameters from NASA's APOD API service docs:

### `api_key`

- Required for normal use
- `DEMO_KEY` works for testing but has lower limits

### `date`

- Format: `YYYY-MM-DD`
- Returns the APOD entry for one specific day
- Cannot be used with `start_date`

### `start_date`

- Format: `YYYY-MM-DD`
- Starts a date-range response

### `end_date`

- Format: `YYYY-MM-DD`
- Ends a date-range response
- If omitted while `start_date` is present, the service defaults `end_date` to the current date

### `count`

- Positive integer
- NASA's APOD API docs say the maximum is `100`
- Returns random APOD entries
- Cannot be combined with `date` or with `start_date` and `end_date`

### `thumbs`

- Boolean-like flag
- Intended for video APODs
- When `true`, the API may include `thumbnail_url` for videos
- In live testing, it also affected archive counts for at least one yearly range, so do not use it when you are trying to compute canonical archive totals

### `hd`

- Legacy flag
- NASA's APOD API repo says it is effectively ignored and high-resolution URLs are returned regardless when they exist

### `concept_tags`

- Documented in the APOD API service repo
- Returns derived concept metadata when enabled
- I did not rely on it in this documentation because your use case is raw asset discovery and archive inventory

## Response Fields

Fields documented by NASA's APOD API service repo and confirmed in live responses:

### Always or commonly present

- `date`
- `title`
- `explanation`
- `media_type`
- `service_version`
- `url`

### Present only when available

- `hdurl`
- `copyright`
- `thumbnail_url`
- `concepts`
- `concept_tags`
- `resource`

## Choosing the Right Asset Field

Use this rule set:

### If `media_type == "image"`

- Prefer `hdurl`
- Fall back to `url`

### If `media_type == "video"`

- `url` is usually the playable or embeddable video URL
- `hdurl` is generally not present
- add `thumbs=true` if you want a preview image

### If `media_type == "other"`

- do not assume the response is directly downloadable as an image
- inspect `url` and treat the item as a special case

## Example Requests

### Latest APOD metadata

```bash
curl "https://api.nasa.gov/planetary/apod?api_key=YOUR_API_KEY"
```

### One specific date

```bash
curl "https://api.nasa.gov/planetary/apod?api_key=YOUR_API_KEY&date=2026-03-27"
```

### Date range, metadata only

```bash
curl "https://api.nasa.gov/planetary/apod?api_key=YOUR_API_KEY&start_date=2026-03-01&end_date=2026-03-27"
```

### Random sample without downloading files

```bash
curl "https://api.nasa.gov/planetary/apod?api_key=YOUR_API_KEY&count=10"
```

### Video-aware query with thumbnails

```bash
curl "https://api.nasa.gov/planetary/apod?api_key=YOUR_API_KEY&start_date=2026-03-01&end_date=2026-03-27&thumbs=true"
```

## Python Example: Build a Metadata Catalogue Only

This example stores metadata only. It does not download the image binaries.

```python
import requests

API_KEY = "YOUR_API_KEY"
BASE_URL = "https://api.nasa.gov/planetary/apod"

params = {
    "api_key": API_KEY,
    "start_date": "2026-03-01",
    "end_date": "2026-03-27",
}

response = requests.get(BASE_URL, params=params, timeout=30)
response.raise_for_status()
items = response.json()

catalogue = []
for item in items:
    catalogue.append(
        {
            "date": item.get("date"),
            "media_type": item.get("media_type"),
            "title": item.get("title"),
            "url": item.get("url"),
            "hdurl": item.get("hdurl"),
            "copyright": item.get("copyright"),
        }
    )

print(f"Indexed {len(catalogue)} APOD records")
```

## Permissions and Reuse

Do not assume every APOD image is free for reuse.

The official APOD permissions page says:

- images are credited to their owners or originating institutions
- some are copyrighted
- NASA images are generally public domain
- for copyrighted images, permission must be obtained from the rights holder

Practical rule:

- if `copyright` is present, treat the image as rights-managed unless you confirm otherwise
- if `copyright` is absent, it is often NASA/public-domain material, but you should still follow NASA/APOD guidance for reuse

## What This Means for Your Project

If your current goal is discovery rather than downloading:

1. Do not download `hdurl` yet.
2. Build a local APOD metadata index keyed by `date`.
3. Store `media_type`, `title`, `url`, `hdurl`, and `copyright`.
4. Filter to `media_type == "image"` when you are ready to use only raw still images.

That gives you a clean way to answer:

- which APOD dates exist
- which ones are images
- which ones have `hdurl`
- which ones may have copyright constraints

without touching the image bytes.

## Sources

- NASA Open APIs overview: <https://api.nasa.gov/assets/html/overview.html>
- NASA API authentication and rate limits: <https://api.nasa.gov/assets/html/authentication.html>
- NASA APOD API service docs and repo: <https://github.com/nasa/apod-api>
- Official APOD archive: <https://apod.nasa.gov/apod/archivepixFull.html>
- Official APOD permissions page: <https://apod.nasa.gov/apod/fap/lib/about_apod.180729.html>
