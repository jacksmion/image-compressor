---
name: image-compressor
description: Image compression and resizing toolkit for JPEG, PNG, WebP, and GIF formats. Use when Claude needs to compress images (by quality percentage, target file size, or automatic optimization) or resize images (specific dimensions or percentage scaling). Supports both single image and batch processing operations.
---

# Image Compressor

Compress and resize images with Python's Pillow library.

## Dependencies

Install required packages:
```bash
pip install Pillow
```

## Quick Start

### Compress by quality percentage
```bash
python scripts/compress_image.py input.jpg output.jpg --quality 80
```

### Compress to target file size
```bash
python scripts/compress_image.py input.jpg output.jpg --target-size 500KB
```

### Resize to specific dimensions
```bash
python scripts/resize_image.py input.jpg output.jpg --size 1920 1080
```

### Resize by percentage
```bash
python scripts/resize_image.py input.jpg output.jpg --scale 50
```

### Batch process multiple images
```bash
python scripts/process_images.py --input-dir ./images --output-dir ./compressed --quality 80
```

## Supported Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)
- WebP (.webp)
- GIF (.gif) - resizing only (compression may convert to static image)

## Workflows

1. **Determine operation type** from user request:
   - Compression request → use `compress_image.py`
   - Resize request → use `resize_image.py`
   - Batch/multiple files → use `process_images.py`

2. **Select appropriate parameters** based on request:
   - Quality percentage (1-100)
   - Target file size (e.g., 500KB, 1MB)
   - Dimensions (width height)
   - Scale percentage (1-100)

3. **Handle batch operations** by using `process_images.py` with directory paths

4. **Preserve aspect ratio** by default when resizing (unless user specifies exact dimensions)

## Script Options

### compress_image.py
- `--quality`: Quality percentage (1-100, default: 85)
- `--target-size`: Target file size (e.g., 500KB, 1MB)
- `--auto`: Automatically determine best compression
- `--format`: Output format (jpg, png, webp; default: same as input)

### resize_image.py
- `--size`: Target dimensions (width height)
- `--scale`: Scale percentage (1-100)
- `--maintain-aspect`: Maintain aspect ratio (default: true)
- `--format`: Output format (jpg, png, webp; default: same as input)

### process_images.py
- `--input-dir`: Input directory path
- `--output-dir`: Output directory path
- `--quality`: Quality percentage for compression
- `--operation`: Operation type (compress, resize, both)
- `--size`: Target dimensions for resize
- `--scale`: Scale percentage for resize
