# Image Compressor

A Python-based image compression and resizing toolkit for JPEG, PNG, WebP, and GIF formats. Supports both single image and batch processing operations.

## Features

- **Compress images** by quality percentage, target file size, or automatic optimization
- **Resize images** to specific dimensions or by percentage scaling
- **Batch processing** for multiple images in a directory
- **Format conversion** between JPEG, PNG, and WebP
- **Preserve aspect ratio** when resizing

## Installation

Install the required dependencies:

```bash
pip install Pillow
```

## Usage

### Compress by Quality

Compress an image to a specific quality percentage (1-100):

```bash
python scripts/compress_image.py input.jpg output.jpg --quality 80
```

### Compress to Target File Size

Compress an image to fit within a specific file size:

```bash
python scripts/compress_image.py input.jpg output.jpg --target-size 500KB
```

### Automatic Compression

Let the script determine optimal compression automatically:

```bash
python scripts/compress_image.py input.jpg output.jpg --auto
```

### Resize to Specific Dimensions

Resize an image to exact dimensions (width x height):

```bash
python scripts/resize_image.py input.jpg output.jpg --size 1920 1080
```

### Resize by Percentage

Resize an image by a scale percentage:

```bash
python scripts/resize_image.py input.jpg output.jpg --scale 50
```

### Batch Processing

Process multiple images in a directory:

```bash
python scripts/process_images.py --input-dir ./images --output-dir ./compressed --quality 80
```

## Supported Formats

| Format | Extensions | Compression | Resizing |
|--------|-----------|-------------|----------|
| JPEG   | .jpg, .jpeg | ✅ | ✅ |
| PNG    | .png | ✅ | ✅ |
| WebP   | .webp | ✅ | ✅ |
| GIF    | .gif | ⚠️ | ✅ |

> **Note:** GIF compression may convert animated images to static frames.

## Script Options

### compress_image.py

| Option | Description |
|--------|-------------|
| `--quality` | Quality percentage (1-100, default: 85) |
| `--target-size` | Target file size (e.g., 500KB, 1MB) |
| `--auto` | Automatically determine best compression |
| `--format` | Output format (jpg, png, webp) |

### resize_image.py

| Option | Description |
|--------|-------------|
| `--size` | Target dimensions (width height) |
| `--scale` | Scale percentage (1-100) |
| `--maintain-aspect` | Maintain aspect ratio (default: true) |
| `--format` | Output format (jpg, png, webp) |

### process_images.py

| Option | Description |
|--------|-------------|
| `--input-dir` | Input directory path |
| `--output-dir` | Output directory path |
| `--quality` | Quality percentage for compression |
| `--operation` | Operation type (compress, resize, both) |
| `--size` | Target dimensions for resize |
| `--scale` | Scale percentage for resize |

## Examples

### Compress all images in a folder

```bash
python scripts/process_images.py --input-dir ./raw_photos --output-dir ./optimized --quality 75
```

### Resize and convert format

```bash
python scripts/resize_image.py photo.png output.webp --size 800 600
```

### Reduce image for email attachment

```bash
python scripts/compress_image.py large_photo.jpg small_photo.jpg --target-size 200KB
```

## License

MIT License

## Author

Created by [jacksmion](https://github.com/jacksmion)
