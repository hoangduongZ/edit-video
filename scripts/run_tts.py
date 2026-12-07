#!/usr/bin/env python3
"""VieNeu-TTS CLI wrapper for F:\\Editvideo_Tool\\edit-video.

Supports all 3 video-editing TTS workflows using VieNeu-TTS v3 Turbo (48 kHz,
CPU/ONNX fp32 by default; automatically uses PyTorch/CUDA if available):

  1. Text / Script -> voiceover.wav (25 preset Vietnamese voices)
     python scripts/run_tts.py --script projects/$DU_AN/input/script.txt \
       --voice "Hải Đăng" --out projects/$DU_AN/work/voiceover.wav

  2. Instant Voice Cloning (3-8s reference clip in share/voices/ or any path)
     python scripts/run_tts.py --script projects/$DU_AN/input/script.txt \
       --ref-audio share/voices/my_voice.wav --out projects/$DU_AN/work/voiceover.wav

  3. SRT Subtitle Dubbing (preset voice OR cloned voice, preserving SRT timing)
     python scripts/run_tts.py --srt projects/$DU_AN/work/source.srt \
       --voice "Mai Anh" --out projects/$DU_AN/work/dub.wav

  4. List available preset voices and local reference clips in share/voices/
     python scripts/run_tts.py --list-voices

Note: Do not modify source files inside tools/vieneu-tts/. This wrapper
automatically re-executes inside tools/vieneu-tts/.venv when needed.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TOOLS_DIR = Path(os.environ.get("VIDEO_TOOLS_DIR", str(ROOT_DIR.parent / "edit-video-toolchain" / "tools")))
VIENEU_DIR = TOOLS_DIR / "vieneu-tts"
VOICES_DIR = ROOT_DIR / "share" / "voices"


def _find_venv_python() -> Path | None:
    candidates = [
        VIENEU_DIR / ".venv" / "Scripts" / "python.exe",  # Windows
        VIENEU_DIR / ".venv" / "bin" / "python",          # Linux / macOS
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def _ensure_venv() -> None:
    """Re-exec inside tools/vieneu-tts/.venv if `vieneu` is not importable."""
    try:
        import vieneu  # noqa: F401
        return
    except ImportError:
        pass

    venv_py = _find_venv_python()
    if venv_py is None:
        sys.stderr.write(
            "[ERROR] Không tìm thấy môi trường tools/vieneu-tts/.venv.\n"
            "Hãy chạy: cd tools/vieneu-tts && uv sync\n"
        )
        sys.exit(1)

    if Path(sys.executable).resolve() == venv_py.resolve():
        sys.stderr.write(
            "[ERROR] Đang chạy trong .venv nhưng không import được `vieneu`.\n"
            "Hãy chạy lại: cd tools/vieneu-tts && uv sync\n"
        )
        sys.exit(1)

    env = os.environ.copy()
    env.setdefault("PYTHONUTF8", "1")
    result = subprocess.run([str(venv_py), str(Path(__file__).resolve()), *sys.argv[1:]], env=env)
    sys.exit(result.returncode)


def _resolve_ref_audio(ref_audio: str) -> Path:
    p = Path(ref_audio)
    if p.exists():
        return p
    candidate = VOICES_DIR / ref_audio
    if candidate.exists():
        return candidate
    raise FileNotFoundError(
        f"Không tìm thấy file giọng mẫu '{ref_audio}' (đã kiểm tra đường dẫn trực tiếp và {VOICES_DIR})."
    )


def _list_local_ref_clips() -> list[Path]:
    if not VOICES_DIR.exists():
        return []
    exts = {".wav", ".mp3", ".flac", ".m4a", ".ogg"}
    return sorted(p for p in VOICES_DIR.iterdir() if p.is_file() and p.suffix.lower() in exts)


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="VieNeu-TTS CLI wrapper (Text/Script, Voice Cloning, SRT Dubbing)."
    )
    src = p.add_mutually_exclusive_group()
    src.add_argument("--text", type=str, help="Đoạn văn bản cần đọc trực tiếp.")
    src.add_argument("--script", type=Path, help="Đường dẫn file kịch bản .txt (UTF-8).")
    src.add_argument("--srt", type=Path, help="Đường dẫn file phụ đề .srt để lồng tiếng.")
    src.add_argument("--list-voices", action="store_true", help="Liệt kê 25 giọng dựng sẵn và clip mẫu trong share/voices/.")

    p.add_argument("--out", "-o", type=Path, help="Đường dẫn file audio đầu ra (.wav).")
    p.add_argument("--voice", type=str, default="Hải Đăng", help="Tên giọng dựng sẵn (mặc định: 'Hải Đăng'). Bị bỏ qua nếu dùng --ref-audio.")
    p.add_argument("--ref-audio", type=str, default=None, help="File audio mẫu 3-8 giây để clone giọng (đường dẫn hoặc tên file trong share/voices/).")
    p.add_argument("--no-denoise", action="store_true", help="Tắt tự động khử nhiễu cho --ref-audio (khi clip mẫu đã thu sạch).")

    # SRT options
    p.add_argument("--no-keep-timing", action="store_true", help="(Chế độ --srt) Không canh theo mốc thời gian SRT; nối tiếp các câu cách nhau --gap giây.")
    p.add_argument("--gap", type=float, default=0.5, help="(Chế độ --srt + --no-keep-timing) Khoảng lặng giữa các câu tính bằng giây (mặc định: 0.5).")

    # Engine options
    p.add_argument("--precision", choices=["fp32", "int8"], default="fp32", help="Độ chính xác ONNX/CPU (mặc định: fp32; chỉ dùng int8 trên CPU có VNNI).")
    p.add_argument("--backend", choices=["auto", "onnx", "pytorch"], default="auto", help="Backend suy luận (mặc định: auto).")
    p.add_argument("--threads", type=int, default=0, help="Số luồng CPU cho ONNX (0 = tự động).")
    p.add_argument("--temperature", type=float, default=0.8, help="Temperature lấy mẫu (mặc định: 0.8).")
    p.add_argument("--max-chars", type=int, default=256, help="Số ký tự tối đa mỗi chunk (mặc định: 256).")
    return p


def _run_srt(tts, args: argparse.Namespace, voice_name: str) -> None:
    import numpy as np
    import soundfile as sf

    # Add tools/vieneu-tts to sys.path so we can reuse apps.srt_speech helpers without duplicating parser logic.
    if str(VIENEU_DIR) not in sys.path:
        sys.path.insert(0, str(VIENEU_DIR))
    from apps.srt_speech import _to_mono_f32, concatenate, lay_on_timeline, parse_srt

    raw = args.srt.read_text(encoding="utf-8-sig", errors="replace")
    cues = parse_srt(raw)
    if not cues:
        raise ValueError(f"File SRT không có câu thoại hợp lệ: {args.srt}")

    sr = int(getattr(tts, "sample_rate", 48000))
    n = len(cues)
    print(f"[SRT] Đã đọc {n} câu thoại từ {args.srt}", flush=True)

    clips: list[np.ndarray] = []
    t0 = time.time()
    for i, cue in enumerate(cues, 1):
        wav = tts.infer(
            cue.text,
            voice=voice_name,
            temperature=args.temperature,
            max_chars=args.max_chars,
        )
        clips.append(_to_mono_f32(wav))
        print(f"  [{i}/{n}] ({time.time() - t0:.1f}s) {cue.text[:60]}", flush=True)

    if args.no_keep_timing:
        track = concatenate(clips, sr, gap_s=args.gap)
        timing_note = f"nối tiếp, cách nhau {args.gap:.2f}s"
    else:
        track, pushed, max_shift = lay_on_timeline(clips, cues, sr)
        timing_note = (
            f"khớp mốc SRT ({pushed} câu bị đẩy lùi, tối đa {max_shift:.1f}s)"
            if pushed
            else "khớp hoàn toàn mốc thời gian SRT"
        )

    peak = float(np.abs(track).max()) if track.size else 0.0
    if peak > 0.98:
        track = track * (0.98 / peak)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(args.out), track, sr)
    dur = len(track) / sr
    print(
        f"[OK] Đã xuất {args.out} ({dur:.1f}s audio, {sr} Hz, {timing_note}) trong {time.time() - t0:.1f}s.",
        flush=True,
    )


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    _ensure_venv()
    args = _build_parser().parse_args()

    if not any([args.list_voices, args.text, args.script, args.srt]):
        _build_parser().print_help()
        sys.exit(2)

    if not args.list_voices and not args.out:
        sys.stderr.write("[ERROR] Cần truyền --out <duong-dan-file.wav>.\n")
        sys.exit(2)

    from vieneu import Vieneu

    print(
        f"[VieNeu-TTS] Đang tải model v3 Turbo (backend={args.backend}, precision={args.precision})...",
        flush=True,
    )
    t_load = time.time()
    tts = Vieneu(
        mode="v3turbo",
        backend=args.backend,
        precision=args.precision,
        threads=args.threads,
    )
    print(f"[VieNeu-TTS] Sẵn sàng sau {time.time() - t_load:.1f}s (sample_rate={tts.sample_rate} Hz).", flush=True)

    if args.list_voices:
        voices = tts.list_preset_voices()
        print(f"\n=== {len(voices)} giọng dựng sẵn (VieNeu-TTS v3 Turbo) ===")
        for label, voice_id in voices:
            print(f"  - {voice_id:18s} | {label}")
        clips = _list_local_ref_clips()
        print(f"\n=== Giọng mẫu clone trong {VOICES_DIR} ({len(clips)} file) ===")
        if clips:
            for c in clips:
                print(f"  - {c.name}")
        else:
            print("  (Chưa có file nào. Đặt clip .wav/.mp3 3-8 giây vào share/voices/ để dùng --ref-audio)")
        return

    # Resolve voice: either clone once via add_voice() or use a preset voice.
    if args.ref_audio:
        ref_path = _resolve_ref_audio(args.ref_audio)
        print(f"[Clone] Đang trích xuất đặc trưng giọng từ: {ref_path} (denoise={not args.no_denoise})...", flush=True)
        voice_name = tts.add_voice(
            "__cloned_voice__",
            str(ref_path),
            denoise=not args.no_denoise,
            save=False,
        )
    else:
        voice_name = args.voice

    if args.srt:
        if not args.srt.exists():
            raise FileNotFoundError(f"Không tìm thấy file SRT: {args.srt}")
        _run_srt(tts, args, voice_name)
        return

    # Text or Script mode
    if args.script:
        if not args.script.exists():
            raise FileNotFoundError(f"Không tìm thấy file kịch bản: {args.script}")
        text = args.script.read_text(encoding="utf-8-sig").strip()
    else:
        text = (args.text or "").strip()

    if not text:
        raise ValueError("Nội dung văn bản trống.")

    t0 = time.time()
    wav = tts.infer(
        text,
        voice=voice_name,
        temperature=args.temperature,
        max_chars=args.max_chars,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    tts.save(wav, str(args.out))
    dur = len(wav) / int(getattr(tts, "sample_rate", 48000))
    elapsed = time.time() - t0
    rtf = elapsed / dur if dur > 0 else 0.0
    print(
        f"[OK] Đã xuất {args.out} ({dur:.1f}s audio, 48 kHz) trong {elapsed:.1f}s (RTF={rtf:.2f}).",
        flush=True,
    )


if __name__ == "__main__":
    main()
