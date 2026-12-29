"""Read the three Mavis ISOs and verify a single-mix QuickTime export."""
import hashlib
import json
import subprocess

import numpy as np
from sync import RATE


def ffmpeg(*args, data=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n", *map(str, args)]
    return subprocess.run(cmd, input=data, stdout=subprocess.PIPE, check=True).stdout


def probe(path):
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", path])
    return json.loads(raw)["streams"]


def read_take(path):
    streams = probe(path)
    video, = [s for s in streams if s["codec_type"] == "video"]
    audio = [s for s in streams if s["codec_type"] == "audio"]
    if (len(audio) != 4 or audio[0]["channels"] != 2 or
            any(s["channels"] != 1 or s["sample_rate"] != "48000"
                or s["codec_name"] not in ("pcm_f32le", "pcm_s24le")
                for s in audio[1:])):
        raise ValueError("Expected stereo mix then three 48 kHz mono PCM tracks, in L/R/lav order")
    if float(video["start_time"]) != 0:
        raise ValueError("Nonzero video origin needs manual sync review")
    n = round(float(video["duration"])*RATE)
    if n < RATE:
        raise ValueError("Need at least one second of video")
    x = np.zeros((n, 3), dtype=np.float32)
    offsets = [round(float(s["start_time"])*RATE) for s in audio[1:]]
    # Mavis can start all audio tracks a few frames after picture. Preserve
    # that common gap only if the preview and all three ISO timestamps agree.
    shared_start = (len(set(offsets)) == 1 and 0 <= offsets[0] <= RATE*.1
                    and "start_time" in audio[0]
                    and round(float(audio[0]["start_time"])*RATE) == offsets[0])
    for i, audio_stream in enumerate(audio[1:]):
        offset = offsets[i]
        raw = ffmpeg("-i", path, "-map", f"0:{audio_stream['index']}", "-f", "f32le", "-")
        samples = np.frombuffer(raw, dtype="<f4")
        if abs(len(samples)+offset-n) > RATE*.05 or (abs(offset) > RATE*.05 and not shared_start):
            raise ValueError("Unexpected ISO length or edit list, check sync")
        begin, end = max(offset, 0), min(n, offset+len(samples))
        x[begin:end, i] = samples[begin-offset:end-offset]
    if (not np.isfinite(x).all() or np.max(abs(x), axis=0).min() < .00001):
        raise ValueError("Missing signal or invalid ISO values. Check armed channels.")
    return x, dict(frames=n, sample_rate=RATE, iso_offsets=offsets,
                   streams=[s["index"] for s in audio[1:]])


def video_fingerprint(path):
    stream, = [s for s in probe(path) if s["codec_type"] == "video"]
    attrs = {k: stream.get(k) for k in ("codec_name", "width", "height", "pix_fmt",
                                        "color_space", "color_range", "color_transfer",
                                        "color_primaries", "nb_frames")}
    attrs["rotation"] = [s["rotation"] for s in stream.get("side_data_list", []) if "rotation" in s]
    pts = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                   "-show_entries", "packet=pts_time", "-of", "csv=p=0", path])
    attrs["pts_sha256"] = hashlib.sha256(pts).hexdigest()
    attrs["video_hash"] = ffmpeg("-i", path, "-map", "0:v:0", "-c", "copy", "-f",
                                 "hash", "-hash", "sha256", "-").decode().strip()
    return attrs


def export(source, wav, fingerprint):
    dest = wav.with_suffix(".mov")
    part = wav.with_suffix(".partial.mov")
    ffmpeg("-i", source, "-i", wav, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
           "-c:a", "pcm_s24le", "-movie_timescale", RATE, "-movflags", "+faststart", part)
    if video_fingerprint(part) != fingerprint:
        raise ValueError("Video data, timing, orientation or colour changed")
    track, = [s for s in probe(part) if s["codec_type"] == "audio"]
    if track["channels"] != 2 or float(track["start_time"]) != 0:
        raise ValueError("Unexpected output audio layout")
    def audio_hash(path):
        return ffmpeg("-i", path, "-map", "0:a:0", "-c", "copy", "-f", "hash", "-hash", "sha256", "-")
    if audio_hash(part) != audio_hash(wav):
        raise ValueError("Audio changed on export")
    dest.hardlink_to(part)
    part.unlink()
    return dest
