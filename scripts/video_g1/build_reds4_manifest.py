#!/usr/bin/env python3
"""Create a deterministic, content-addressed manifest for paired REDS4 frames.

This tool does not download, transform, decode, or infer on the dataset. It only
verifies that the expected sequence/frame paths exist on both sides and hashes
the exact bytes present on disk.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Iterable

DEFAULT_CLIPS = ("000", "011", "015", "020")
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}


class ManifestError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def image_files(root: Path, clips: tuple[str, ...]) -> dict[str, Path]:
    if not root.is_dir():
        raise ManifestError(f"Directory does not exist: {root}")
    result: dict[str, Path] = {}
    allowed = set(clips)
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ManifestError(f"Symlinks are not accepted in dataset custody: {path}")
        if not path.is_file() or path.suffix.lower() not in IMAGE_SUFFIXES:
            continue
        relative = path.relative_to(root)
        if not relative.parts or relative.parts[0] not in allowed:
            raise ManifestError(f"Image outside expected clip directories: {relative}")
        key = relative.as_posix()
        if key in result:
            raise ManifestError(f"Duplicate relative path: {key}")
        result[key] = path
    return result


def build_manifest(
    lq_root: Path,
    gt_root: Path,
    clips: tuple[str, ...] = DEFAULT_CLIPS,
    expected_frames_per_clip: int = 100,
) -> dict:
    if len(set(clips)) != len(clips):
        raise ManifestError("Clip identifiers must be unique")
    if expected_frames_per_clip < 1:
        raise ManifestError("expected_frames_per_clip must be positive")

    lq = image_files(lq_root, clips)
    gt = image_files(gt_root, clips)
    lq_keys, gt_keys = set(lq), set(gt)
    missing_gt = sorted(lq_keys - gt_keys)
    missing_lq = sorted(gt_keys - lq_keys)
    if missing_gt or missing_lq:
        raise ManifestError(
            f"Input/GT path mismatch; missing_gt={missing_gt[:10]}, "
            f"missing_lq={missing_lq[:10]}"
        )

    records = []
    per_clip = {}
    for clip in clips:
        keys = sorted(k for k in lq_keys if k.split("/", 1)[0] == clip)
        count = len(keys)
        per_clip[clip] = count
        frame_ids = [Path(key).stem for key in keys]
        if len(set(frame_ids)) != len(frame_ids):
            raise ManifestError(f"Clip {clip} contains duplicate frame identifiers")
        if count != expected_frames_per_clip:
            raise ManifestError(
                f"Clip {clip} has {count} paired frames; expected "
                f"{expected_frames_per_clip}"
            )
        for key in keys:
            lq_path, gt_path = lq[key], gt[key]
            records.append({
                "clip_id": clip,
                "frame_id": Path(key).stem,
                "relative_path": key,
                "input": {
                    "bytes": lq_path.stat().st_size,
                    "sha256": sha256_file(lq_path),
                },
                "ground_truth": {
                    "bytes": gt_path.stat().st_size,
                    "sha256": sha256_file(gt_path),
                },
            })

    expected_total = len(clips) * expected_frames_per_clip
    if len(records) != expected_total:
        raise ManifestError(f"Found {len(records)} pairs; expected {expected_total}")

    body = {
        "schema": "EIS-REDS4-INPUT-MANIFEST-001",
        "dataset": "REDS4",
        "clip_ids": list(clips),
        "expected_frames_per_clip": expected_frames_per_clip,
        "paired_frame_count": len(records),
        "per_clip_frame_count": per_clip,
        "input_root_label": lq_root.name,
        "ground_truth_root_label": gt_root.name,
        "records": records,
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    body["manifest_sha256"] = hashlib.sha256(canonical).hexdigest()
    return body


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lq-root", type=Path, required=True)
    parser.add_argument("--gt-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--clips", nargs="+", default=list(DEFAULT_CLIPS))
    parser.add_argument("--expected-frames-per-clip", type=int, default=100)
    args = parser.parse_args()

    try:
        manifest = build_manifest(
            args.lq_root,
            args.gt_root,
            tuple(args.clips),
            args.expected_frames_per_clip,
        )
    except (ManifestError, OSError) as exc:
        parser.error(str(exc))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": "INPUT_CUSTODY_PASS",
        "manifest": str(args.output),
        "manifest_sha256": manifest["manifest_sha256"],
        "paired_frame_count": manifest["paired_frame_count"],
        "per_clip_frame_count": manifest["per_clip_frame_count"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
