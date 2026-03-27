# cosmos-feed 🌌

Automatically download NASA's Astronomy Picture of the Day (APOD) images, crop and watermark them for Instagram, and generate a content calendar — all on autopilot.

Detailed APOD API notes are in [`docs/APOD_API_DOCUMENTATION.md`](docs/APOD_API_DOCUMENTATION.md).

## Project Structure

```
cosmos-feed/
├── .env                  ← NASA API key (not committed)
├── .venv/                ← Local virtual environment
├── data/                 ← Generated downloads, processed images, and calendar
├── main.py               ← Entry point + daily scheduler
├── downloader.py         ← Fetches APOD data & downloads HD images
├── processor.py          ← Center-crops to 1080×1080 & adds watermark
├── requirements.txt
└── README.md
```

## Setup

### 1. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Add your NASA API key

Create a `.env` file in the project root (or edit the existing one):

```
NASA_API_KEY=your_api_key_here
```

You can get a free API key at [https://api.nasa.gov](https://api.nasa.gov).

### 3. Run the project

```bash
python main.py
```

This will:

1. Fetch 10 random APOD image entries from NASA (skipping videos).
2. Download the HD images into `data/nasa_images/`.
3. Center-crop and resize each image to **1080×1080** pixels.
4. Add a semi-transparent watermark bar: `🌌 @cosmos-feed | Source: NASA`.
5. Save Instagram-ready images to `data/instagram_ready/`.
6. Generate/update `data/content_calendar.csv` with captions and hashtags.
7. Schedule the pipeline to re-run **every day at 8:00 AM**.

### Run individual modules

```bash
# Download only
python downloader.py

# Process only (requires images in data/nasa_images/)
python processor.py
```

## Content Calendar

The generated `data/content_calendar.csv` contains:

| Column      | Description                                      |
|-------------|--------------------------------------------------|
| date        | APOD date                                        |
| title       | Image title                                      |
| caption     | Explanation (≤220 chars) + hashtags              |
| image_file  | Filename in `data/instagram_ready/`              |
| status      | `pending` by default — update as you post        |

## License

Images are courtesy of NASA. Check individual image copyrights in the `.txt` metadata files.
