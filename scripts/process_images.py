#!/usr/bin/env python3
"""Batch process multiple images with compression and/or resizing."""

import argparse
import os
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("Error: Pillow is not installed. Run: pip install Pillow")
    sys.exit(1)


def parse_size(size_str):
    """Parse file size string like '500KB' or '1MB' to bytes."""
    size_str = size_str.upper().strip()
    if 'KB' in size_str:
        return int(float(size_str.replace('KB', '')) * 1024)
    elif 'MB' in size_str:
        return int(float(size_str.replace('MB', '')) * 1024 * 1024)
    else:
        return int(size_str)


def get_format_by_path(path):
    """Get PIL format from file extension."""
    ext = Path(path).suffix.lower()
    format_map = {
        '.jpg': 'JPEG',
        '.jpeg': 'JPEG',
        '.png': 'PNG',
        '.webp': 'WEBP',
        '.gif': 'GIF',
    }
    return format_map.get(ext, 'JPEG')


def compress_image(img, output_path, quality=85, output_format='JPEG'):
    """Compress image by quality."""
    # Convert mode if needed
    if output_format == 'JPEG' and img.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'P':
            img = img.convert('RGBA')
        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
        img = background
    elif img.mode == 'P':
        img = img.convert('RGB')

    save_kwargs = {'quality': quality, 'optimize': True}
    if output_format == 'PNG':
        save_kwargs = {'optimize': True}
    elif output_format == 'WEBP':
        save_kwargs = {'quality': quality, 'method': 6}

    img.save(output_path, format=output_format, **save_kwargs)
    return output_path


def resize_image(img, output_path, size=None, scale=None, maintain_aspect=True, output_format='JPEG'):
    """Resize image."""
    original_width, original_height = img.size

    if size:
        width, height = size
        if maintain_aspect:
            scale_w = width / original_width
            scale_h = height / original_height
            scale_factor = min(scale_w, scale_h)
            new_width = int(original_width * scale_factor)
            new_height = int(original_height * scale_factor)
        else:
            new_width, new_height = width, height
    elif scale:
        scale_factor = scale / 100.0
        new_width = int(original_width * scale_factor)
        new_height = int(original_height * scale_factor)
    else:
        new_width, new_height = original_width, original_height

    resized = img.resize((new_width, new_height), Image.LANCZOS)

    # Convert mode if needed
    if output_format == 'JPEG' and resized.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', resized.size, (255, 255, 255))
        if resized.mode == 'P':
            resized = resized.convert('RGBA')
        background.paste(resized, mask=resized.split()[-1] if resized.mode == 'RGBA' else None)
        resized = background
    elif resized.mode == 'P':
        resized = resized.convert('RGB')

    save_kwargs = {'quality': 95, 'optimize': True}
    if output_format == 'PNG':
        save_kwargs = {'optimize': True}
    elif output_format == 'WEBP':
        save_kwargs = {'quality': 95, 'method': 6}

    resized.save(output_path, format=output_format, **save_kwargs)
    return output_path, new_width, new_height


def process_images(input_dir, output_dir, operation='compress', quality=85,
                   size=None, scale=None, output_format=None):
    """Process all images in input directory."""
    input_path = Path(input_dir)
    output_path = Path(output_dir)

    # Create output directory
    output_path.mkdir(parents=True, exist_ok=True)

    # Supported image extensions
    image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.tiff'}

    # Find all images
    image_files = [f for f in input_path.iterdir()
                   if f.is_file() and f.suffix.lower() in image_extensions]

    if not image_files:
        print(f"No images found in {input_dir}")
        return

    print(f"Found {len(image_files)} image(s) to process")

    processed = 0
    errors = 0

    for img_file in image_files:
        try:
            img = Image.open(img_file)
            print(f"\nProcessing: {img_file.name}")

            # Determine output format
            fmt = output_format or get_format_by_path(img_file)
            out_file = output_path / f"{img_file.stem}.{output_format or img_file.suffix[1:]}"

            if operation == 'compress':
                compress_image(img, str(out_file), quality, fmt)
                original_size = img_file.stat().st_size
                new_size = out_file.stat().st_size
                print(f"  Compressed: {original_size / 1024:.1f}KB -> {new_size / 1024:.1f}KB")

            elif operation == 'resize':
                _, new_w, new_h = resize_image(img, str(out_file), size, scale, True, fmt)
                print(f"  Resized: {img.size[0]}x{img.size[1]} -> {new_w}x{new_h}")

            elif operation == 'both':
                # First resize, then compress
                temp_img = img.copy()
                temp_img = temp_img.resize((size[0], size[1]) if size else temp_img.size, Image.LANCZOS)
                compress_image(temp_img, str(out_file), quality, fmt)
                print(f"  Resized and compressed")

            processed += 1

        except Exception as e:
            print(f"  Error: {e}")
            errors += 1

    print(f"\n{'='*50}")
    print(f"Processing complete: {processed} succeeded, {errors} failed")


def main():
    parser = argparse.ArgumentParser(description='Batch process images')
    parser.add_argument('--input-dir', required=True, help='Input directory path')
    parser.add_argument('--output-dir', required=True, help='Output directory path')
    parser.add_argument('--operation', choices=['compress', 'resize', 'both'],
                        default='compress', help='Operation type')
    parser.add_argument('--quality', type=int, default=85,
                        help='Quality percentage for compression (default: 85)')
    parser.add_argument('--size', type=int, nargs=2, metavar=('WIDTH', 'HEIGHT'),
                        help='Target dimensions for resize')
    parser.add_argument('--scale', type=int, help='Scale percentage for resize')
    parser.add_argument('--format', choices=['jpg', 'png', 'webp'],
                        help='Output format')

    args = parser.parse_args()

    if not os.path.exists(args.input_dir):
        print(f"Error: Input directory not found: {args.input_dir}")
        sys.exit(1)

    output_format = None
    if args.format:
        format_map = {'jpg': 'JPEG', 'png': 'PNG', 'webp': 'WEBP'}
        output_format = format_map[args.format]

    process_images(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        operation=args.operation,
        quality=args.quality,
        size=args.size,
        scale=args.scale,
        output_format=output_format
    )


if __name__ == '__main__':
    main()
