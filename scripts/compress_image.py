#!/usr/bin/env python3
"""Compress images by quality, target file size, or automatic optimization."""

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


def compress_by_quality(input_path, output_path, quality, output_format=None):
    """Compress image by quality percentage."""
    img = Image.open(input_path)

    # Convert RGBA to RGB for JPEG
    if output_format == 'JPEG' and img.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'P':
            img = img.convert('RGBA')
        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
        img = background
    elif img.mode == 'P':
        img = img.convert('RGB')

    fmt = output_format or get_format_by_path(output_path)

    save_kwargs = {'quality': quality, 'optimize': True}
    if fmt == 'PNG':
        save_kwargs = {'optimize': True}
    elif fmt == 'WEBP':
        save_kwargs = {'quality': quality, 'method': 6}

    img.save(output_path, format=fmt, **save_kwargs)

    original_size = os.path.getsize(input_path)
    new_size = os.path.getsize(output_path)
    reduction = (1 - new_size / original_size) * 100

    print(f"Compressed: {input_path} -> {output_path}")
    print(f"  Size: {original_size / 1024:.1f}KB -> {new_size / 1024:.1f}KB ({reduction:.1f}% reduction)")

    return output_path


def compress_by_target_size(input_path, output_path, target_size, output_format=None):
    """Compress image to target file size using binary search."""
    img = Image.open(input_path)

    # Convert RGBA to RGB for JPEG
    fmt = output_format or get_format_by_path(output_path)
    if fmt == 'JPEG' and img.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'P':
            img = img.convert('RGBA')
        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
        img = background
    elif img.mode == 'P':
        img = img.convert('RGB')

    # Binary search for optimal quality
    low, high = 1, 100
    best_quality = 85
    best_path = None

    while low <= high:
        mid = (low + high) // 2
        temp_path = output_path + '.tmp'

        save_kwargs = {'quality': mid, 'optimize': True}
        if fmt == 'PNG':
            save_kwargs = {'optimize': True}
        elif fmt == 'WEBP':
            save_kwargs = {'quality': mid, 'method': 6}

        img.save(temp_path, format=fmt, **save_kwargs)
        current_size = os.path.getsize(temp_path)

        if current_size <= target_size:
            best_quality = mid
            best_path = temp_path
            low = mid + 1
        else:
            high = mid - 1

        os.remove(temp_path)

    # Save with best quality
    save_kwargs = {'quality': best_quality, 'optimize': True}
    if fmt == 'PNG':
        save_kwargs = {'optimize': True}
    elif fmt == 'WEBP':
        save_kwargs = {'quality': best_quality, 'method': 6}

    img.save(output_path, format=fmt, **save_kwargs)

    original_size = os.path.getsize(input_path)
    new_size = os.path.getsize(output_path)
    reduction = (1 - new_size / original_size) * 100

    print(f"Compressed to target size: {input_path} -> {output_path}")
    print(f"  Size: {original_size / 1024:.1f}KB -> {new_size / 1024:.1f}KB (target: {target_size / 1024:.1f}KB)")
    print(f"  Quality used: {best_quality}")

    return output_path


def compress_auto(input_path, output_path, output_format=None):
    """Automatically compress with sensible defaults."""
    img = Image.open(input_path)

    # Determine strategy based on image characteristics
    original_size = os.path.getsize(input_path)

    if original_size > 2 * 1024 * 1024:  # > 2MB
        quality = 75
    elif original_size > 1024 * 1024:  # > 1MB
        quality = 80
    elif original_size > 500 * 1024:  # > 500KB
        quality = 85
    else:
        quality = 90

    return compress_by_quality(input_path, output_path, quality, output_format)


def main():
    parser = argparse.ArgumentParser(description='Compress images')
    parser.add_argument('input', help='Input image path')
    parser.add_argument('output', help='Output image path')
    parser.add_argument('--quality', type=int, help='Quality percentage (1-100)')
    parser.add_argument('--target-size', help='Target file size (e.g., 500KB, 1MB)')
    parser.add_argument('--auto', action='store_true', help='Automatic compression')
    parser.add_argument('--format', choices=['jpg', 'png', 'webp'], help='Output format')

    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: Input file not found: {args.input}")
        sys.exit(1)

    output_format = None
    if args.format:
        format_map = {'jpg': 'JPEG', 'png': 'PNG', 'webp': 'WEBP'}
        output_format = format_map[args.format]

    if args.target_size:
        target_bytes = parse_size(args.target_size)
        compress_by_target_size(args.input, args.output, target_bytes, output_format)
    elif args.quality:
        compress_by_quality(args.input, args.output, args.quality, output_format)
    elif args.auto:
        compress_auto(args.input, args.output, output_format)
    else:
        # Default to 85% quality
        compress_by_quality(args.input, args.output, 85, output_format)


if __name__ == '__main__':
    main()
