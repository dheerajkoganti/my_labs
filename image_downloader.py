#!/usr/bin/env python3
"""
Image Downloader Script
Downloads images from a list of URLs and saves them to a zip file.
"""

import requests
import zipfile
import os
from pathlib import Path
from urllib.parse import urlparse
import sys


def download_images(urls, output_zip='now_images.zip'):
    """
    Download images from a list of URLs and save them to a zip file.

    Args:
        urls: List of image URLs
        output_zip: Output zip file name (default: 'now_images.zip')
    """
    # Create a temporary directory for downloaded images
    temp_dir = 'temp_images'
    os.makedirs(temp_dir, exist_ok=True)

    downloaded_files = []

    print(f"Starting download of {len(urls)} images...\n")

    for idx, url in enumerate(urls, 1):
        url = url.strip()
        if not url:
            continue

        try:
            print(f"[{idx}/{len(urls)}] Downloading: {url}")

            # Send GET request to download the image
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            # Extract filename from URL or generate one
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)

            # If no filename in URL, generate one
            if not filename or '.' not in filename:
                # Try to get extension from content-type
                content_type = response.headers.get('content-type', '')
                ext = 'jpg'  # default
                if 'png' in content_type:
                    ext = 'png'
                elif 'gif' in content_type:
                    ext = 'gif'
                elif 'webp' in content_type:
                    ext = 'webp'
                filename = f"image_{idx}.{ext}"

            # Save image to temp directory
            filepath = os.path.join(temp_dir, filename)

            # Handle duplicate filenames
            counter = 1
            original_filepath = filepath
            while os.path.exists(filepath):
                name, ext = os.path.splitext(original_filepath)
                filepath = f"{name}_{counter}{ext}"
                counter += 1

            with open(filepath, 'wb') as f:
                f.write(response.content)

            downloaded_files.append(filepath)
            print(f"  ✓ Saved as: {os.path.basename(filepath)}")

        except requests.exceptions.RequestException as e:
            print(f"  ✗ Error downloading {url}: {e}")
        except Exception as e:
            print(f"  ✗ Unexpected error: {e}")

    # Create zip file
    if downloaded_files:
        print(f"\nCreating zip file: {output_zip}")
        with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for filepath in downloaded_files:
                zipf.write(filepath, os.path.basename(filepath))

        print(f"✓ Successfully created {output_zip} with {len(downloaded_files)} images")

        # Clean up temp directory
        for filepath in downloaded_files:
            os.remove(filepath)
        os.rmdir(temp_dir)
        print(f"✓ Cleaned up temporary files")
    else:
        print("\n✗ No images were downloaded successfully")
        if os.path.exists(temp_dir):
            os.rmdir(temp_dir)


def main():
    """Main function to handle user input and start download."""
    print("=" * 60)
    print("Image Downloader Script")
    print("=" * 60)
    print("\nPaste your image URLs below (one per line).")
    print("Press Ctrl+D (Linux/Mac) or Ctrl+Z then Enter (Windows) when done.\n")

    # Read URLs from stdin
    urls = []
    try:
        for line in sys.stdin:
            line = line.strip()
            if line:
                urls.append(line)
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        return

    if not urls:
        print("No URLs provided. Exiting.")
        return

    print(f"\nReceived {len(urls)} URLs")

    # Download images
    download_images(urls)


if __name__ == '__main__':
    main()
