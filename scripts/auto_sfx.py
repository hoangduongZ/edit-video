#!/usr/bin/env python3
"""Auto SFX Engine for F:\\Editvideo_Tool\\edit-video.

Automatically places and mixes subtle, punchy sound effects (whoosh, pop, ding,
impact, riser, sparkle, click...) onto any edited video based on:
  1. Visual scene cuts detected via FFmpeg (`--auto-scene`)
  2. Subtitle / script emphasis cues from Whisper `.srt` (`--srt`)
  3. Custom JSON cue sheet (`--cues`) for precise AI-agent or manual control

Preserves original video stream (`-c:v copy`) and uses non-normalizing `amix` +
`alimiter` so voiceover loudness is never reduced and audio never clips.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SFX_DIR = (
    ROOT_DIR / "share" / "sfx"
    if (ROOT_DIR / "share" / "sfx").exists()
    else ROOT_DIR / "projects" / "share" / "sfx"
)

# Short human-friendly aliases for newly added real SFX files in projects/share/sfx/
SFX_ALIASES = {
    "tonal_hit": "01_resonant_tonal_hit",
    "chime_sting": "02_metallic_chime_sting",
    "glitch": "03_digital_glitch_burst",
    "ticks": "04_rapid_electronic_ticks",
    "cinematic_whoosh": "05_cinematic_whoosh_impact",
    "static_hit": "06_sharp_static_hit",
    "bass_drop": "07_deep_bass_drop",
    "wobble": "08_cartoon_wobble_bounce",
    "siren": "ambulance siren sound - youtube",
    "cicadas": "anime cicadas chirping satisfying sound effect",
    "glass_break": "broken mirror effect for video #short #saarvendra #effects #ytshorts",
    "right_wrong_pack": "correct and incorrect sound effect - right or wrong - youtube",
    "cute_pop": "cute pop sound effects (1)",
    "ding_real": "ding sound effect",
    "iphone_ding": "iphone notification sound effect (ping-ding)",
    "money": "money sound",
    "mouse_click": "mouse click",
    "pop_cartoon": "pop cartoon",
    "riser_real": "riser - sound effect (free)",
    "shocked": "shocked sound effect",
    "bgm_piano": "snaptt.me-90838386",
    "dizzy": "sound effects - cartoon dizzy - youtube",
    "twinkle": "twinkle - sound effect (1)",
    "whoosh_01": "whoosh 01",
}

# Default max clip duration (seconds) for long downloaded SFX so they never overrun a video
DEFAULT_TRIM_SECONDS = {
    "siren": 2.2,
    "cicadas": 3.0,
    "glass_break": 1.8,
    "dizzy": 2.0,
    "iphone_ding": 1.6,
    "cute_pop": 0.9,
    "riser_real": 2.5,
    "right_wrong_pack": 1.5,
}

# Priority order when two cues collide within min_gap (higher wins)
SFX_PRIORITY = {
    "bass_drop": 6,
    "shocked": 6,
    "cinematic_whoosh": 5,
    "impact": 5,
    "punch": 5,
    "tonal_hit": 5,
    "riser": 5,
    "riser_real": 5,
    "money": 5,
    "correct": 4,
    "wrong": 4,
    "error": 4,
    "ding_real": 4,
    "ding": 4,
    "chime_sting": 4,
    "twinkle": 4,
    "sparkle": 4,
    "glitch": 4,
    "whoosh_01": 3,
    "whoosh_deep": 3,
    "whoosh": 3,
    "swoosh_out": 2,
    "pop_cartoon": 2,
    "pop": 2,
    "mouse_click": 2,
    "ticks": 2,
    "pop_soft": 1,
    "click": 1,
    "oof": 3,
    "dizzy": 3,
    "wobble": 2,
    "static_hit": 3,
    "iphone_ding": 4,
    "glass_break": 5,
    "siren": 5,
}

# Keyword rules for Vietnamese & English subtitles
RE_NUMBER_LIST = re.compile(
    r"(\b\d+\s*(%|triệu|tỷ|tỉ|nghìn|ngàn|k|m|b|lần|bước|cách|mẹo|lý do|phút|giây)\b"
    r"|\b(bước|số|top|điều|thứ)\s*\d+\b"
    r"|\b(đầu tiên|thứ nhất|thứ hai|thứ ba|cuối cùng)\b)",
    re.IGNORECASE | re.UNICODE,
)
RE_MONEY_DEAL = re.compile(
    r"\b(giá|rẻ|ưu đãi|giảm giá|khuyến mãi|sale|săn deal|săn sớm|tiết kiệm|miễn phí|free|voucher|giỏ hàng)\b",
    re.IGNORECASE | re.UNICODE,
)
RE_WRONG_WARN = re.compile(
    r"\b(sai lầm|đừng|không nên|tuyệt đối không|nguy hiểm|cảnh báo|hại|bệnh|mất ngủ|stress|suy nhược|chóng mặt)\b",
    re.IGNORECASE | re.UNICODE,
)
RE_SHOCK = re.compile(
    r"\b(bất ngờ|không ngờ|sốc|bí mật|sự thật|giật mình|kinh ngạc)\b",
    re.IGNORECASE | re.UNICODE,
)
RE_EMPHASIS = re.compile(
    r"(!|\b(quan trọng|lưu ý|đặc biệt|mẹo|tip|hack|chú ý|chuẩn|hiệu quả|cực kỳ|siêu|đỉnh|secret|important)\b)",
    re.IGNORECASE | re.UNICODE,
)
RE_CTA_POSITIVE = re.compile(
    r"\b(đăng ký|follow|theo dõi|like|thả tim|subscribe|thành công|hoàn thành|"
    r"tuyệt vời|xong rồi|chúc mừng|lưu lại|chia sẻ|ngủ ngon)\b",
    re.IGNORECASE | re.UNICODE,
)


@dataclass
class SfxCue:
    time: float
    sfx: str
    volume: float = 1.0
    reason: str = ""
    start: float = 0.0
    duration: float | None = None


def _run(cmd: list[str], capture: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def probe_video(video_path: Path) -> tuple[float, bool]:
    """Return (duration_seconds, has_audio)."""
    res = _run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type",
            "-of",
            "json",
            str(video_path),
        ]
    )
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {res.stderr.strip()}")
    data = json.loads(res.stdout)
    duration = float(data.get("format", {}).get("duration", 0.0))
    has_audio = any(s.get("codec_type") == "audio" for s in data.get("streams", []))
    return duration, has_audio


def load_sfx_library(sfx_dir: Path) -> dict[str, Path]:
    """Map stem name (lowercase) + aliases -> file path for audio files."""
    if not sfx_dir.exists():
        return {}
    lib: dict[str, Path] = {}
    for ext in ("*.wav", "*.mp3", "*.aac", "*.ogg", "*.m4a", "*.flac"):
        for p in sorted(sfx_dir.glob(ext)):
            lib[p.stem.lower()] = p
    # Register human-friendly aliases when target stems exist
    for alias, stem in SFX_ALIASES.items():
        if stem in lib:
            lib[alias] = lib[stem]
    return lib


def detect_scene_cues(video_path: Path, threshold: float = 14.0, duration: float = 0.0) -> list[SfxCue]:
    """Detect visual scene transitions using FFmpeg scdet filter."""
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(video_path),
        "-vf",
        f"scdet=threshold={threshold}",
        "-an",
        "-f",
        "null",
        "-",
    ]
    res = _run(cmd)
    # FFmpeg scdet logs lines like:
    # [scdet @ ...] lavfi.scd.score: 42.123, lavfi.scd.time: 3.500
    pattern = re.compile(r"lavfi\.scd\.score:\s*([\d.]+),\s*lavfi\.scd\.time:\s*([\d.]+)")
    cues: list[SfxCue] = []
    whoosh_cycle = ["whoosh", "whoosh_deep", "swoosh_out"]
    idx = 0
    for match in pattern.finditer(res.stderr):
        score = float(match.group(1))
        t = float(match.group(2))
        if t < 0.35 or (duration > 0 and t > duration - 0.35):
            continue
        # Slightly lead the transition by 80ms so the whoosh peaks right on the cut
        lead_t = max(0.0, round(t - 0.08, 3))
        if score >= threshold * 2.5:
            sfx_name = "whoosh_deep"
            vol = 0.9
        else:
            sfx_name = whoosh_cycle[idx % len(whoosh_cycle)]
            vol = 0.8
            idx += 1
        cues.append(SfxCue(time=lead_t, sfx=sfx_name, volume=vol, reason=f"scene_cut(score={score:.1f})"))
    return cues


def _parse_srt_time(ts: str) -> float:
    h, m, s_ms = ts.strip().split(":")
    s, ms = s_ms.replace(".", ",").split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def detect_srt_cues(srt_path: Path) -> list[SfxCue]:
    """Analyze Whisper .srt subtitles to place emphasis SFX."""
    text = srt_path.read_text(encoding="utf-8-sig", errors="replace")
    blocks = re.split(r"\r?\n\r?\n+", text.strip())
    cues: list[SfxCue] = []
    time_re = re.compile(r"(\d{2}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,.]\d{3})")

    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        tm = None
        content_start = 0
        for i, ln in enumerate(lines):
            m = time_re.search(ln)
            if m:
                tm = m
                content_start = i + 1
                break
        if not tm or content_start >= len(lines):
            continue
        start_s = round(_parse_srt_time(tm.group(1)), 3)
        sub_text = " ".join(lines[content_start:])

        if RE_MONEY_DEAL.search(sub_text):
            cues.append(SfxCue(time=start_s, sfx="money", volume=0.75, reason=f"srt_money:{sub_text[:30]}"))
        elif RE_SHOCK.search(sub_text):
            cues.append(SfxCue(time=start_s, sfx="shocked", volume=0.75, reason=f"srt_shock:{sub_text[:30]}"))
        elif RE_CTA_POSITIVE.search(sub_text):
            cues.append(SfxCue(time=start_s, sfx="twinkle", volume=0.80, reason=f"srt_cta:{sub_text[:30]}"))
        elif RE_WRONG_WARN.search(sub_text):
            cues.append(SfxCue(time=start_s, sfx="error", volume=0.70, reason=f"srt_warn:{sub_text[:30]}"))
        elif RE_EMPHASIS.search(sub_text):
            cues.append(SfxCue(time=start_s, sfx="ding_real", volume=0.80, reason=f"srt_emphasis:{sub_text[:30]}"))
        elif RE_NUMBER_LIST.search(sub_text):
            cues.append(SfxCue(time=start_s, sfx="pop_cartoon", volume=0.80, reason=f"srt_number:{sub_text[:30]}"))
        elif "?" in sub_text:
            cues.append(SfxCue(time=start_s, sfx="pop_soft", volume=0.75, reason=f"srt_question:{sub_text[:30]}"))
    return cues


def load_json_cues(cues_path: Path) -> list[SfxCue]:
    data = json.loads(cues_path.read_text(encoding="utf-8-sig"))
    cues: list[SfxCue] = []
    for item in data:
        cues.append(
            SfxCue(
                time=round(float(item["time"]), 3),
                sfx=str(item["sfx"]).strip().lower(),
                volume=float(item.get("volume", 1.0)),
                reason=str(item.get("reason", "manual")),
                start=float(item.get("start", 0.0)),
                duration=float(item["duration"]) if item.get("duration") is not None else None,
            )
        )
    return cues


def resolve_cues(
    cues: list[SfxCue],
    lib: dict[str, Path],
    min_gap: float,
    duration: float,
    max_cues: int | None = None,
) -> list[SfxCue]:
    """Filter unknown SFX, clamp to duration, and enforce min_gap keeping higher priority."""
    valid = [c for c in cues if c.sfx in lib and 0.0 <= c.time < max(0.1, duration - 0.1)]
    valid.sort(key=lambda c: (c.time, -SFX_PRIORITY.get(c.sfx, 0)))

    kept: list[SfxCue] = []
    for cue in valid:
        if not kept:
            kept.append(cue)
            continue
        prev = kept[-1]
        if cue.time - prev.time < min_gap:
            # Replace previous only if new cue has strictly higher priority (and prev isn't manual)
            if prev.reason != "manual" and (
                cue.reason == "manual" or SFX_PRIORITY.get(cue.sfx, 0) > SFX_PRIORITY.get(prev.sfx, 0)
            ):
                kept[-1] = cue
        else:
            kept.append(cue)

    if max_cues is not None and len(kept) > max_cues:
        kept = kept[:max_cues]
    return kept


def mix_sfx_into_video(
    video_path: Path,
    output_path: Path,
    cues: list[SfxCue],
    lib: dict[str, Path],
    has_audio: bool,
    duration: float,
    sfx_volume: float = 0.40,
) -> None:
    """Mix SFX cues into video_path using FFmpeg without re-encoding video."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not cues:
        # No cues to mix; copy cleanly
        res = _run(["ffmpeg", "-y", "-i", str(video_path), "-c", "copy", str(output_path)])
        if res.returncode != 0:
            raise RuntimeError(f"FFmpeg copy failed: {res.stderr}")
        return

    cmd: list[str] = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "warning", "-i", str(video_path)]
    for cue in cues:
        cmd.extend(["-i", str(lib[cue.sfx])])

    filter_parts: list[str] = []
    mix_inputs: list[str] = []

    if has_audio:
        filter_parts.append("[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[base]")
    else:
        filter_parts.append(
            f"anullsrc=channel_layout=stereo:sample_rate=48000,atrim=duration={duration:.3f}[base]"
        )
    mix_inputs.append("[base]")

    for idx, cue in enumerate(cues, start=1):
        delay_ms = max(0, int(round(cue.time * 1000)))
        vol = max(0.0, min(2.0, cue.volume * sfx_volume))
        label = f"s{idx}"
        trim_dur = cue.duration if cue.duration is not None else DEFAULT_TRIM_SECONDS.get(cue.sfx)
        trim_chain = ""
        if cue.start > 0 or trim_dur is not None:
            if trim_dur is not None:
                fade_d = min(0.25, trim_dur * 0.25)
                fade_st = max(0.0, trim_dur - fade_d)
                trim_chain = (
                    f"atrim=start={cue.start:.3f}:duration={trim_dur:.3f},"
                    f"asetpts=PTS-STARTPTS,afade=t=out:st={fade_st:.3f}:d={fade_d:.3f},"
                )
            else:
                trim_chain = f"atrim=start={cue.start:.3f},asetpts=PTS-STARTPTS,"
        filter_parts.append(
            f"[{idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"{trim_chain}volume={vol:.3f},adelay={delay_ms}|{delay_ms}[{label}]"
        )
        mix_inputs.append(f"[{label}]")

    n_inputs = len(mix_inputs)
    # normalize=0 keeps base voiceover at full original loudness; alimiter prevents clipping
    filter_parts.append(
        f"{''.join(mix_inputs)}amix=inputs={n_inputs}:duration=first:dropout_transition=0:normalize=0,"
        f"alimiter=limit=0.95:attack=5:release=50[aout]"
    )

    filter_complex = ";".join(filter_parts)
    cmd.extend(
        [
            "-filter_complex",
            filter_complex,
            "-map",
            "0:v:0",
            "-map",
            "[aout]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(output_path),
        ]
    )

    res = _run(cmd)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg mix failed:\n{res.stderr}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Tự động thêm Sound Effects (SFX) nhấn nhá vào video bằng FFmpeg."
    )
    parser.add_argument("-i", "--input", required=True, help="Đường dẫn video đầu vào (.mp4)")
    parser.add_argument("-o", "--output", help="Đường dẫn video đầu ra (.mp4). Bỏ qua nếu dùng --dry-run.")
    parser.add_argument("--sfx-dir", default=str(DEFAULT_SFX_DIR), help="Thư mục chứa file SFX (.wav/.mp3)")
    parser.add_argument("--auto-scene", action="store_true", help="Tự động phát hiện chuyển cảnh để gắn whoosh")
    parser.add_argument("--scene-threshold", type=float, default=14.0, help="Ngưỡng scdet (mặc định 14.0)")
    parser.add_argument("--srt", help="File phụ đề .srt từ Whisper để tự động nhấn nhá theo từ khóa/số liệu")
    parser.add_argument("--cues", help="File JSON danh sách SFX thủ công/do AI tạo")
    parser.add_argument("--hook", default="impact", help="SFX mở đầu tại 0.05s (mặc định: impact; đặt 'none' để tắt)")
    parser.add_argument("--sfx-volume", type=float, default=0.40, help="Âm lượng tổng SFX so với voice (mặc định 0.40)")
    parser.add_argument("--min-gap", type=float, default=1.2, help="Khoảng cách tối thiểu (giây) giữa 2 SFX (mặc định 1.2)")
    parser.add_argument("--save-cues", help="Lưu danh sách SFX đã chọn ra file JSON để kiểm tra/chỉnh sửa")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ phân tích và in danh sách SFX, không render video")
    parser.add_argument("--list-sfx", action="store_true", help="Liệt kê các SFX sẵn có trong thư mục SFX")

    # Allow `--list-sfx` without requiring `-i`
    if "--list-sfx" in sys.argv:
        lib = load_sfx_library(DEFAULT_SFX_DIR)
        print(f"SFX available in {DEFAULT_SFX_DIR} ({len(lib)}):")
        for name, path in lib.items():
            print(f"  - {name:14s} ({path.name})")
        return

    args = parser.parse_args()
    video_path = Path(args.input).resolve()
    if not video_path.exists():
        sys.exit(f"Error: Input video not found: {video_path}")

    sfx_dir = Path(args.sfx_dir).resolve()
    lib = load_sfx_library(sfx_dir)
    if not lib:
        sys.exit(f"Error: No SFX files found in {sfx_dir}. Run scripts/generate_sfx_pack.py first.")

    duration, has_audio = probe_video(video_path)
    raw_cues: list[SfxCue] = []

    # Default to --auto-scene if neither --auto-scene, --srt, nor --cues was specified
    use_auto_scene = args.auto_scene or (not args.srt and not args.cues)

    if args.hook and args.hook.lower() != "none" and not args.cues:
        raw_cues.append(SfxCue(time=0.05, sfx=args.hook.lower(), volume=0.75, reason="opening_hook"))

    if use_auto_scene:
        raw_cues.extend(detect_scene_cues(video_path, threshold=args.scene_threshold, duration=duration))

    if args.srt:
        srt_path = Path(args.srt).resolve()
        if not srt_path.exists():
            sys.exit(f"Error: SRT file not found: {srt_path}")
        raw_cues.extend(detect_srt_cues(srt_path))

    if args.cues:
        cues_path = Path(args.cues).resolve()
        if not cues_path.exists():
            sys.exit(f"Error: Cues JSON not found: {cues_path}")
        raw_cues.extend(load_json_cues(cues_path))

    final_cues = resolve_cues(raw_cues, lib=lib, min_gap=args.min_gap, duration=duration)

    print(f"Video: {video_path.name} ({duration:.2f}s, has_audio={has_audio})")
    print(f"Selected {len(final_cues)} SFX cues (min_gap={args.min_gap}s, sfx_volume={args.sfx_volume}):")
    for c in final_cues:
        print(f"  {c.time:6.2f}s  [{c.sfx:12s}] vol={c.volume:.2f}  ({c.reason})")

    if args.save_cues:
        save_path = Path(args.save_cues).resolve()
        save_path.parent.mkdir(parents=True, exist_ok=True)
        save_path.write_text(json.dumps([asdict(c) for c in final_cues], ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Saved cue sheet to: {save_path}")

    if args.dry_run:
        return

    if not args.output:
        sys.exit("Error: --output is required unless --dry-run is set.")

    output_path = Path(args.output).resolve()
    mix_sfx_into_video(
        video_path=video_path,
        output_path=output_path,
        cues=final_cues,
        lib=lib,
        has_audio=has_audio,
        duration=duration,
        sfx_volume=args.sfx_volume,
    )
    print(f"Done! Output saved to: {output_path}")


if __name__ == "__main__":
    main()
