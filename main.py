import os
import argparse
import time
import schedule
import pandas as pd
from datetime import datetime

from downloader import run_downloader, sanitize_filename
from processor import run_processor

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
CSV_PATH = os.path.join(DATA_DIR, "content_calendar.csv")
HASHTAGS = "#NASA #Space #Astronomy #APOD #Universe"


def build_caption(explanation):
    """Trim explanation to 220 characters and append hashtags."""
    if len(explanation) > 220:
        explanation = explanation[:220] + "..."
    return f"{explanation} {HASHTAGS}"


def generate_content_calendar(entries):
    """Create or append to content_calendar.csv from downloaded entries."""
    os.makedirs(DATA_DIR, exist_ok=True)
    rows = []
    for entry in entries:
        date = entry.get("date", "unknown")
        title = entry.get("title", "untitled")
        explanation = entry.get("explanation", "")
        safe_title = sanitize_filename(title)
        image_file = f"{date}_{safe_title}.jpg"

        rows.append({
            "date": date,
            "title": title,
            "caption": build_caption(explanation),
            "image_file": image_file,
            "status": "pending",
        })

    new_df = pd.DataFrame(rows)

    if os.path.exists(CSV_PATH):
        existing_df = pd.read_csv(CSV_PATH)
        # Avoid duplicate entries by date + title
        existing_keys = set(zip(existing_df["date"], existing_df["title"]))
        new_df = new_df[
            ~new_df.apply(lambda r: (r["date"], r["title"]) in existing_keys, axis=1)
        ]
        combined = pd.concat([existing_df, new_df], ignore_index=True)
    else:
        combined = new_df

    combined.to_csv(CSV_PATH, index=False)
    print(f"Content calendar updated: {len(combined)} total entries in {CSV_PATH}")


def run_pipeline():
    """Execute the full download → process → calendar pipeline."""
    start = datetime.now()
    print(f"\n{'='*50}")
    print(f"cosmos-feed pipeline started at {start.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}\n")

    # Step 1: Download
    entries = run_downloader()

    # Step 2: Process
    processed_count = run_processor()

    # Step 3: Content calendar
    if entries:
        generate_content_calendar(entries)

    # Summary
    elapsed = (datetime.now() - start).total_seconds()
    print(f"\n{'='*50}")
    print(f"Pipeline complete!")
    print(f"  Downloaded: {len(entries)} images")
    print(f"  Processed:  {processed_count} images")
    print(f"  Time taken: {elapsed:.1f}s")
    print(f"{'='*50}\n")


def main():
    """Run the pipeline once or keep it scheduled daily at 8:00 AM."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run the pipeline once and exit.",
    )
    args = parser.parse_args()

    run_pipeline()

    if args.once:
        return

    schedule.every().day.at("08:00").do(run_pipeline)
    print("Scheduler active – pipeline will run daily at 08:00 AM.")
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        print("\nScheduler stopped. Goodbye!")


if __name__ == "__main__":
    main()
