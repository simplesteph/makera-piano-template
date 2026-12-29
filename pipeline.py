"""The prepare command works today. Render requires the engineer's implementation."""
import argparse
import json
from pathlib import Path

import soundfile as sf

import engineer
from media import read_take, video_fingerprint, export
from sync import RATE, align, sync_events, sync_plan


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def prepare(source, folder):
    audio, info = read_take(source)
    timing = sync_plan(sync_events(audio), len(audio))
    folder.mkdir(parents=True, exist_ok=False)
    save(folder / "sync.json", {"source": info, "timing": timing})
    if timing["status"] == "unverified":
        raise ValueError("Check sync.json. No reliable clap match, no render attempted.")
    audio[:, 2] = align(audio[:, 2], timing)
    inputs = {}
    for channel, name in enumerate(("left", "right", "lav")):
        inputs[name] = folder / (name + ".wav")
        sf.write(inputs[name], audio[:, channel], RATE, subtype="FLOAT")
    return inputs, timing, info["frames"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "render"])
    parser.add_argument("source", type=Path)
    parser.add_argument("folder", type=Path, help="New job directory")
    parser.add_argument("--profile", type=Path)
    args = parser.parse_args()
    if args.command == "render" and not args.profile:
        parser.error("render needs --profile and the engineer implementation")
    inputs, timing, frames = prepare(args.source, args.folder)
    if args.command == "prepare":
        print(args.folder / "sync.json")
        return
    profile = json.loads(args.profile.read_text())
    fingerprint = video_fingerprint(args.source)
    plan = engineer.calibrate(inputs, timing, profile)
    save(args.folder / "plan.json", plan)
    master = args.folder / "master.wav"
    engineer.bounce(inputs, plan, profile, master)
    measurements = engineer.verify(master, plan, profile, frames)
    movie = export(args.source, master, fingerprint)
    save(args.folder / "report.json", dict(timing=timing, measurements=measurements,
                                          picture_verified=True, movie=movie.name))
    print(movie)


if __name__ == "__main__":
    main()
