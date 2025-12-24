# Image Downloader Script

A Python script that downloads images from a list of URLs and saves them to a zip file.

## Requirements

```bash
pip install requests
```

## Usage

### Method 1: Paste URLs directly

Run the script and paste your URLs:

```bash
python3 image_downloader.py
```

Then paste your URLs (one per line) and press Ctrl+D (Linux/Mac) or Ctrl+Z then Enter (Windows) when done.

### Method 2: From a text file

Create a text file with URLs (one per line):

```bash
python3 image_downloader.py < urls.txt
```

### Method 3: Pipe URLs

```bash
echo -e "https://example.com/image1.jpg\nhttps://example.com/image2.png" | python3 image_downloader.py
```

## Output

- Downloaded images are saved to `now_images.zip` in the current directory
- Each image is named based on its URL or sequentially numbered
- Progress and errors are displayed during download

## Example

```bash
$ python3 image_downloader.py
============================================================
Image Downloader Script
============================================================

Paste your image URLs below (one per line).
Press Ctrl+D (Linux/Mac) or Ctrl+Z then Enter (Windows) when done.

https://i.ibb.co/example1.jpg
https://i.ibb.co/example2.png
https://i.ibb.co/example3.jpg
^D

Received 3 URLs
Starting download of 3 images...

[1/3] Downloading: https://i.ibb.co/example1.jpg
  ✓ Saved as: example1.jpg
[2/3] Downloading: https://i.ibb.co/example2.png
  ✓ Saved as: example2.png
[3/3] Downloading: https://i.ibb.co/example3.jpg
  ✓ Saved as: example3.jpg

Creating zip file: now_images.zip
✓ Successfully created now_images.zip with 3 images
✓ Cleaned up temporary files
```
