import os
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
INPUT_DIR = os.path.join(DATA_DIR, "nasa_images")
OUTPUT_DIR = os.path.join(DATA_DIR, "instagram_ready")

TARGET_SIZE = 1080
WATERMARK_TEXT = "\U0001f30c @cosmos-feed | Source: NASA"
BAR_HEIGHT = 50
BAR_OPACITY = 160  # 0-255, semi-transparent


def center_crop_square(img):
    """Crop the largest center square from an image."""
    width, height = img.size
    side = min(width, height)
    left = (width - side) // 2
    top = (height - side) // 2
    right = left + side
    bottom = top + side
    return img.crop((left, top, right, bottom))


def add_watermark(img):
    """Add a semi-transparent black bar at the bottom with white text."""
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Draw semi-transparent black bar at the bottom
    bar_top = img.height - BAR_HEIGHT
    draw.rectangle(
        [(0, bar_top), (img.width, img.height)],
        fill=(0, 0, 0, BAR_OPACITY),
    )

    # Try to load a TrueType font; fall back to default if unavailable
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
    except (OSError, IOError):
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except (OSError, IOError):
            font = ImageFont.load_default()

    # Center the text in the bar
    bbox = draw.textbbox((0, 0), WATERMARK_TEXT, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    text_x = (img.width - text_width) // 2
    text_y = bar_top + (BAR_HEIGHT - text_height) // 2

    draw.text((text_x, text_y), WATERMARK_TEXT, fill=(255, 255, 255, 255), font=font)

    # Composite the overlay onto the image
    img = Image.alpha_composite(img.convert("RGBA"), overlay)
    return img.convert("RGB")


def process_image(input_path, output_path):
    """Crop, resize, watermark a single image and save it."""
    img = Image.open(input_path)
    img = center_crop_square(img)
    img = img.resize((TARGET_SIZE, TARGET_SIZE), Image.LANCZOS)
    img = add_watermark(img)
    img.save(output_path, "JPEG", quality=95)


def run_processor():
    """Process all images in data/nasa_images/ and save to data/instagram_ready/."""
    if not os.path.isdir(INPUT_DIR):
        print("No data/nasa_images/ directory found to process.")
        return 0

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    image_files = [
        f for f in os.listdir(INPUT_DIR)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ]

    if not image_files:
        print("No images found in data/nasa_images/ to process.")
        return 0

    processed = 0
    for filename in image_files:
        input_path = os.path.join(INPUT_DIR, filename)
        output_path = os.path.join(OUTPUT_DIR, filename)

        if os.path.exists(output_path):
            print(f"  Already processed: {filename}")
            processed += 1
            continue

        try:
            print(f"  Processing: {filename}")
            process_image(input_path, output_path)
            processed += 1
        except Exception as e:
            print(f"  Failed to process {filename}: {e}")

    print(f"Processing complete: {processed} images ready for Instagram.")
    return processed


if __name__ == "__main__":
    run_processor()
