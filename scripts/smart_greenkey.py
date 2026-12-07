#!/usr/bin/env python3
"""Smart Exterior-Connected Green-Screen Keyer (protects green products in hand).

Uses HSV saturation + green-excess thresholding combined with exterior
connected-component flood-fill from frame borders so green products held by the
speaker (like An Than Vuong) remain 100% solid and vibrant while the green
screen background is cleanly removed with smooth anti-aliased edges.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np


def compute_bg_mask(frame_bgr: np.ndarray, protect_green_product: bool = True) -> np.ndarray:
    """Return float32 foreground alpha in [0, 1] at full frame resolution.

    1.0 = foreground, 0.0 = green screen background.
    """
    h, w = frame_bgr.shape[:2]
    # Work at half-res for speed and cleaner morphological stability, then upscale alpha
    sw, sh = w // 2, h // 2
    small = cv2.resize(frame_bgr, (sw, sh), interpolation=cv2.INTER_AREA)

    b = small[:, :, 0].astype(np.int16)
    g = small[:, :, 1].astype(np.int16)
    r = small[:, :, 2].astype(np.int16)
    max_rb = np.maximum(r, b)
    green_excess = g - max_rb

    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    hue = hsv[:, :, 0]       # 0..179 (green screen is ~55..75, i.e. 110..150 deg)
    sat = hsv[:, :, 1]       # 0..255
    val = hsv[:, :, 2]       # 0..255

    if protect_green_product:
        # Strict saturation & green-excess so darker/less-saturated green product box NEVER triggers
        is_green_core = (
            (hue >= 48) & (hue <= 82)
            & (sat >= 176)
            & (val >= 75)
            & (green_excess >= 68)
        )
        yy, xx = np.ogrid[:sh, :sw]
        in_corner_zone = (yy > int(sh * 0.80)) & ((xx < int(sw * 0.16)) | (xx > int(sw * 0.80)))
        is_green_corner = (
            in_corner_zone
            & (hue >= 44) & (hue <= 86)
            & (sat >= 120)
            & (val >= 38)
            & (green_excess >= 22)
        )
        candidate_bg = (is_green_core | is_green_corner).astype(np.uint8)
    else:
        # No green product in hand: safely remove shadowed green curtain folds too
        # while strictly avoiding navy blue scrubs (hue ~95..115) and black hair (low green_excess)
        candidate_bg = (
            (hue >= 42) & (hue <= 85)
            & (sat >= 95)
            & (val >= 32)
            & (green_excess >= 18)
        ).astype(np.uint8)

    if protect_green_product:
        # Connected components: ONLY keep background components touching the TOP, LEFT, or RIGHT border
        # so an isolated green product held inside the silhouette is NEVER keyed out!
        num_labels, labels = cv2.connectedComponents(candidate_bg, connectivity=4)
        border_labels = set()
        border_labels.update(np.unique(labels[0, :]).tolist())      # top edge
        border_labels.update(np.unique(labels[:, 0]).tolist())      # left edge
        border_labels.update(np.unique(labels[:, -1]).tolist())     # right edge
        border_labels.discard(0)
        bg_mask = np.isin(labels, list(border_labels)).astype(np.uint8)
    else:
        # No green product held: remove enclosed arm-torso green pockets cleanly too
        bg_mask = candidate_bg.copy()

    # Soft edge refinement: ONLY expand 2px into green-tinted halo pixels immediately bordering bg_mask
    # (never reaches inside the product box!)
    dilated_bg = cv2.dilate(bg_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)), iterations=1)
    halo_ring = (dilated_bg > 0) & (bg_mask == 0)
    is_halo_green = halo_ring & (hue >= 42) & (hue <= 86) & (green_excess >= 24) & (sat >= 90)
    bg_mask[is_halo_green] = 1

    # Convert to foreground alpha (1 = fg, 0 = bg) and smooth slightly for clean hair edges
    fg_alpha = (1.0 - bg_mask.astype(np.float32))
    fg_alpha = cv2.GaussianBlur(fg_alpha, (3, 3), 0.7)
    # Slight matte choke on outer fringe to kill any remaining 1px green rim
    fg_alpha = np.clip((fg_alpha - 0.12) / 0.88, 0.0, 1.0)

    # Upscale alpha smoothly back to full resolution
    return cv2.resize(fg_alpha, (w, h), interpolation=cv2.INTER_LINEAR)


def composite_frame(
    fg_bgr: np.ndarray,
    bg_bgr: np.ndarray,
    scale: float = 1.08,
    hflip: bool = True,
    protect_green_product: bool = True,
) -> np.ndarray:
    """Optionally hflip, scale-crop bottom-aligned, key, despill edge rim, and composite over bg_bgr."""
    h, w = fg_bgr.shape[:2]
    fg = cv2.flip(fg_bgr, 1) if hflip else fg_bgr

    if scale > 1.0:
        nw, nh = int(round(w * scale)), int(round(h * scale))
        fg_scaled = cv2.resize(fg, (nw, nh), interpolation=cv2.INTER_LINEAR)
        x0 = (nw - w) // 2
        y0 = nh - h  # bottom-aligned so speaker stays anchored at bottom
        fg = fg_scaled[y0:y0 + h, x0:x0 + w]

    alpha = compute_bg_mask(fg, protect_green_product=protect_green_product)

    # Local edge-only green despill (ONLY where 0.01 < alpha < 0.99, so the interior
    # of the green An Than Vuong box has alpha == 1.0 and is 100% UNTOUCHED!)
    edge_band = (alpha > 0.01) & (alpha < 0.99)
    if np.any(edge_band):
        fg_out = fg.copy()
        b_ch = fg_out[:, :, 0].astype(np.int16)
        g_ch = fg_out[:, :, 1].astype(np.int16)
        r_ch = fg_out[:, :, 2].astype(np.int16)
        max_rb = np.maximum(r_ch, b_ch)
        despilled_g = np.minimum(g_ch, max_rb + 8)
        fg_out[:, :, 1] = np.where(edge_band, despilled_g, g_ch).astype(np.uint8)
    else:
        fg_out = fg

    a3 = alpha[:, :, None]
    out = (fg_out.astype(np.float32) * a3 + bg_bgr.astype(np.float32) * (1.0 - a3))
    return np.clip(out, 0, 255).astype(np.uint8)


def prepare_bg(bg_path: Path, w: int, h: int, blur_sigma: float = 8.0) -> np.ndarray:
    bg = cv2.imread(str(bg_path), cv2.IMREAD_COLOR)
    if bg is None:
        raise FileNotFoundError(f"Background image not found: {bg_path}")
    bh, bw = bg.shape[:2]
    scale = max(w / bw, h / bh)
    nw, nh = int(round(bw * scale)), int(round(bh * scale))
    bg = cv2.resize(bg, (nw, nh), interpolation=cv2.INTER_AREA)
    x0 = (nw - w) // 2
    y0 = (nh - h) // 2
    bg = bg[y0:y0 + h, x0:x0 + w]
    if blur_sigma > 0:
        bg = cv2.GaussianBlur(bg, (0, 0), sigmaX=blur_sigma, sigmaY=blur_sigma)
    return bg


def main() -> None:
    parser = argparse.ArgumentParser(description="Smart green-screen keyer protecting green products.")
    parser.add_argument("-i", "--input", required=True, help="Input green-screen video")
    parser.add_argument("-b", "--bg", required=True, help="Background image")
    parser.add_argument("-o", "--output", required=True, help="Output MP4 path (or directory with --test-times)")
    parser.add_argument("--scale", type=float, default=1.08, help="Foreground zoom factor (default 1.08)")
    parser.add_argument("--blur", type=float, default=8.0, help="Background blur sigma (default 8.0)")
    parser.add_argument("--no-flip", action="store_true", help="Do not horizontally flip foreground")
    parser.add_argument("--no-green-product", action="store_true", help="Relax green threshold for shadowed folds when no green product is in hand")
    parser.add_argument("--test-times", help="Comma-separated seconds to render test JPGs into --output dir")
    args = parser.parse_args()
    do_flip = not args.no_flip
    protect_green = not args.no_green_product

    cap = cv2.VideoCapture(args.input)
    if not cap.isOpened():
        sys.exit(f"Cannot open video: {args.input}")

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    bg = prepare_bg(Path(args.bg), w, h, blur_sigma=args.blur)

    if args.test_times:
        out_dir = Path(args.output)
        out_dir.mkdir(parents=True, exist_ok=True)
        for ts_str in args.test_times.split(","):
            ts = float(ts_str.strip())
            cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000.0)
            ok, frame = cap.read()
            if not ok:
                continue
            comp = composite_frame(frame, bg, scale=args.scale, hflip=do_flip, protect_green_product=protect_green)
            out_img = out_dir / f"test_{ts:05.1f}s.jpg"
            cv2.imwrite(str(out_img), comp, [cv2.IMWRITE_JPEG_QUALITY, 92])
            print(f"Saved {out_img}")
        cap.release()
        return

    # Full video pipe to FFmpeg (preserves original audio cleanly!)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{w}x{h}", "-r", f"{fps:.6f}", "-i", "-",
        "-i", args.input,
        "-map", "0:v:0", "-map", "1:a:0?",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "16",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        str(out_path),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        comp = composite_frame(frame, bg, scale=args.scale, hflip=do_flip, protect_green_product=protect_green)
        proc.stdin.write(comp.tobytes())
        idx += 1
        if idx % 150 == 0 or idx == total:
            print(f"Processed {idx}/{total} frames ({idx * 100 // max(1, total)}%)", flush=True)

    proc.stdin.close()
    ret = proc.wait()
    cap.release()
    if ret != 0:
        sys.exit(f"FFmpeg exited with code {ret}")
    print(f"Done! Saved {out_path}")


if __name__ == "__main__":
    main()
