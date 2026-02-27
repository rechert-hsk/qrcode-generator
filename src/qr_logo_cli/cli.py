#!/usr/bin/env python3

from __future__ import annotations

import argparse
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw
from qrcode.constants import ERROR_CORRECT_H


def build_qr_base(data: str, size: int, border: int, fill: str, background: str) -> Image.Image:
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=12,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)

    image = qr.make_image(fill_color=fill, back_color=background).convert("RGBA")
    return image.resize((size, size), Image.Resampling.NEAREST)


def prepare_logo(logo_path: Path, qr_size: int, logo_scale: float) -> tuple[Image.Image, Image.Image]:
    logo = Image.open(logo_path).convert("RGBA")

    max_logo_size = int(qr_size * logo_scale)
    if max_logo_size <= 0:
        raise ValueError("Logo scale is too small.")

    logo.thumbnail((max_logo_size, max_logo_size), Image.Resampling.LANCZOS)

    padding = max(6, int(min(logo.size) * 0.15))
    bg_size = (logo.width + 2 * padding, logo.height + 2 * padding)
    bg = Image.new("RGBA", bg_size, (255, 255, 255, 0))

    radius = max(8, int(min(bg_size) * 0.12))
    mask = Image.new("L", bg_size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, bg_size[0], bg_size[1]), radius=radius, fill=240)

    card = Image.new("RGBA", bg_size, (255, 255, 255, 255))
    bg.paste(card, (0, 0), mask)

    return logo, bg


def embed_logo(qr_image: Image.Image, logo_path: Path, logo_scale: float) -> Image.Image:
    logo, bg = prepare_logo(logo_path, qr_image.width, logo_scale)

    center_x = qr_image.width // 2
    center_y = qr_image.height // 2

    bg_x = center_x - (bg.width // 2)
    bg_y = center_y - (bg.height // 2)

    logo_x = center_x - (logo.width // 2)
    logo_y = center_y - (logo.height // 2)

    composed = qr_image.copy()
    composed.paste(bg, (bg_x, bg_y), bg)
    composed.paste(logo, (logo_x, logo_y), logo)
    return composed


def parse_args() -> argparse.Namespace:
    default_logo = Path(__file__).with_name("logo.png")

    parser = argparse.ArgumentParser(
        description="Generate a PNG QR code and embed a centered logo.",
    )
    parser.add_argument(
        "data",
        help="Text/URL payload to encode in the QR code.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="qrcode.png",
        help="Output PNG file path (default: qrcode.png).",
    )
    parser.add_argument(
        "-l",
        "--logo",
        default=str(default_logo),
        help="Path to a PNG logo image (default: bundled package logo).",
    )
    parser.add_argument(
        "-s",
        "--size",
        type=int,
        default=1024,
        help="Output image width/height in pixels (default: 1024).",
    )
    parser.add_argument(
        "--border",
        type=int,
        default=4,
        help="QR border modules (default: 4).",
    )
    parser.add_argument(
        "--logo-scale",
        type=float,
        default=0.22,
        help="Maximum logo size relative to QR size, 0-1 (default: 0.22).",
    )
    parser.add_argument(
        "--fill",
        default="black",
        help="QR foreground color (default: black).",
    )
    parser.add_argument(
        "--background",
        default="white",
        help="QR background color (default: white).",
    )
    return parser.parse_args()


def validate_args(args: argparse.Namespace) -> None:
    if args.size < 128:
        raise ValueError("--size must be at least 128.")
    if args.border < 0:
        raise ValueError("--border cannot be negative.")
    if not 0.05 <= args.logo_scale <= 0.4:
        raise ValueError("--logo-scale must be between 0.05 and 0.4.")


def main() -> None:
    args = parse_args()
    validate_args(args)

    output = Path(args.output)
    logo = Path(args.logo)

    if not logo.exists():
        raise FileNotFoundError(f"Logo file not found: {logo}")

    qr_base = build_qr_base(
        data=args.data,
        size=args.size,
        border=args.border,
        fill=args.fill,
        background=args.background,
    )
    final_image = embed_logo(qr_base, logo_path=logo, logo_scale=args.logo_scale)

    output.parent.mkdir(parents=True, exist_ok=True)
    final_image.save(output, format="PNG")
    print(f"Wrote QR PNG to: {output.resolve()}")


if __name__ == "__main__":
    main()
