import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
NASA_API_KEY = os.getenv("NASA_API_KEY")
APOD_URL = "https://api.nasa.gov/planetary/apod"
SAVE_DIR = os.path.join(DATA_DIR, "nasa_images")


def sanitize_filename(title):
    """Remove characters that are unsafe for filenames."""
    return re.sub(r'[\\/*?:"<>|]', "", title).strip()


def fetch_apod_entries(count=10):
    """Fetch APOD entries from NASA API, skipping videos."""
    if not NASA_API_KEY:
        raise ValueError("NASA_API_KEY is not set. Add it to your .env file.")

    params = {"api_key": NASA_API_KEY, "count": count}
    response = requests.get(APOD_URL, params=params, timeout=30)
    response.raise_for_status()
    entries = response.json()
    return [e for e in entries if e.get("media_type") == "image"]


def download_image(url, filepath):
    """Download an image from a URL to a local filepath."""
    response = requests.get(url, stream=True, timeout=60)
    response.raise_for_status()
    with open(filepath, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)


def save_metadata(entry, txt_path):
    """Save title, explanation, and copyright to a .txt file."""
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(f"Title: {entry.get('title', 'N/A')}\n\n")
        f.write(f"Explanation: {entry.get('explanation', 'N/A')}\n\n")
        f.write(f"Copyright: {entry.get('copyright', 'Public Domain')}\n")


def run_downloader():
    """Main download pipeline. Returns list of downloaded entry dicts."""
    os.makedirs(SAVE_DIR, exist_ok=True)

    print("Fetching APOD entries from NASA...")
    try:
        entries = fetch_apod_entries(count=10)
    except (ValueError, requests.RequestException) as e:
        print(f"Download skipped: {e}")
        return []

    print(f"Found {len(entries)} image entries (videos skipped).")

    downloaded = []

    for entry in entries:
        date = entry.get("date", "unknown")
        title = sanitize_filename(entry.get("title", "untitled"))
        hdurl = entry.get("hdurl") or entry.get("url")

        if not hdurl:
            print(f"  Skipping {date} – no image URL available.")
            continue

        filename = f"{date}_{title}.jpg"
        filepath = os.path.join(SAVE_DIR, filename)
        txt_path = os.path.join(SAVE_DIR, f"{date}_{title}.txt")

        if os.path.exists(filepath):
            print(f"  Already exists: {filename}")
            downloaded.append(entry)
            continue

        try:
            print(f"  Downloading: {filename}")
            download_image(hdurl, filepath)
            save_metadata(entry, txt_path)
            downloaded.append(entry)
        except requests.RequestException as e:
            print(f"  Failed to download {filename}: {e}")

    print(f"Download complete: {len(downloaded)} images ready.")
    return downloaded


if __name__ == "__main__":
    run_downloader()
