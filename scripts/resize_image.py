#!/usr/bin/env python3
"""Resize images by specific dimensions or percentage scaling."""

import argparse
import os
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("Error: Pillow is not installed. Run: pip install Pillow")
    sys.exit(1)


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


def resize_by_dimensions(input_path, output_path, width, height, maintain_aspect=True, output_format=None):
    """Resize image to specific dimensions."""
    img = Image.open(input_path)

    original_width, original_height = img.size

    if maintain_aspect:
        # Calculate scaling factor to fit within dimensions
        scale_w = width / original_width
        scale_h = height / original_height
        scale = min(scale_w, scale_h)
        new_width = int(original_width * scale)
        new_height = int(original_height * scale)
    else:
        new_width, new_height = width, height

    # Use high-quality resampling
    resized = img.resize((new_width, new_height), Image.LANCZOS)

    # Handle format conversion
    fmt = output_format or get_format_by_path(output_path)
    if fmt == 'JPEG' and resized.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', resized.size, (255, 255, 255))
        if resized.mode == 'P':
            resized = resized.convert('RGBA')
        background.paste(resized, mask=resized.split()[-1] if resized.mode == 'RGBA' else None)
        resized = background
    elif resized.mode == 'P':
        resized = resized.convert('RGB')

    save_kwargs = {'quality': 95, 'optimize': True}
    if fmt == 'PNG':
        save_kwargs = {'optimize': True}
    elif fmt == 'WEBP':
        save_kwargs = {'quality': 95, 'method': 6}

    resized.save(output_path, format=fmt, **save_kwargs)

    print(f"Resized: {input_path} -> {output_path}")
    print(f"  Size: {original_width}x{original_height} -> {new_width}x{new_height}")

    return output_path


def resize_by_scale(input_path, output_path, scale_percent, output_format=None):
    """Resize image by percentage scale."""
    img = Image.open(input_path)

    original_width, original_height = img.size
    scale = scale_percent / 100.0
    new_width = int(original_width * scale)
    new_height = int(original_height * scale)

    resized = img.resize((new_width, new_height), Image.LANCZOS)

    # Handle format conversion
    fmt = output_format or get_format_by_path(output_path)
    if fmt == 'JPEG' and resized.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', resized.size, (255, 255, 255))
        if resized.mode == 'P':
            resized = resized.convert('RGBA')
        background.paste(resized, mask=resized.split()[-1] if resized.mode == 'RGBA' else None)
        resized = background
    elif resized.mode == 'P':
        resized = resized.convert('RGB')

    save_kwargs = {'quality': 95, 'optimize': True}
    if fmt == 'PNG':
        save_kwargs = {'optimize': True}
    elif fmt == 'WEBP':
        save_kwargs = {'quality': 95, 'method': 6}

    resized.save(output_path, format=fmt, **save_kwargs)

    print(f"Resized: {input_path} -> {output_path}")
    print(f"  Size: {original_width}x{original_height} -> {new_width}x{new_height} ({scale_percent}%)")

    return output_path


def main():
    parser = argparse.ArgumentParser(description='Resize images')
    parser.add_argument('input', help='Input image path')
    parser.add_argument('output', help='Output image path')
    parser.add_argument('--size', type=int, nargs=2, metavar=('WIDTH', 'HEIGHT'),
                        help='Target dimensions (width height)')
    parser.add_argument('--scale', type=int, help='Scale percentage (1-100)')
    parser.add_argument('--no-maintain-aspect', action='store_true',
                        help='Do not maintain aspect ratio')
    parser.add_argument('--format', choices=['jpg', 'png', 'webp'], help='Output format')

    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: Input file not found: {args.input}")
        sys.exit(1)

    if not args.size and not args.scale:
        print("Error: Please specify either --size or --scale")
        sys.exit(1)

    output_format = None
    if args.format:
        format_map = {'jpg': 'JPEG', 'png': 'PNG', 'webp': 'WEBP'}
        output_format = format_map[args.format]

    maintain_aspect = not args.no_maintain_aspect

    if args.size:
        resize_by_dimensions(args.input, args.output, args.size[0], args.size[1],
                           maintain_aspect, output_format)
    elif args.scale:
        resize_by_scale(args.input, args.output, args.scale, output_format)


if __name__ == '__main__':
    main()
