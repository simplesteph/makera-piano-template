import numpy as np
import pytest
import soundfile as sf

from media import ffmpeg, read_take, export, video_fingerprint
from sync import RATE, align, sync_events, sync_plan


def impulses(delays):
    x = np.zeros(((len(delays)+1)*RATE, 3), dtype="float32")
    for i, d in enumerate(delays, 1):
        x[i*RATE-10, 0] = .25
        x[i*RATE+10, 1] = .25
        x[i*RATE+d, 2] = .5
    return x


@pytest.mark.parametrize("delay", [-1920, 0, 525, 3560])
def test_measured_delay_and_no_wrap(delay):
    x = impulses([delay]*3)
    plan = sync_plan(sync_events(x), len(x))
    assert plan["status"] == "constant" and plan["advance_samples"] == delay
    np.testing.assert_array_equal(np.flatnonzero(align(x[:, 2], plan)), [RATE, 2*RATE, 3*RATE])


@pytest.mark.parametrize("lags", [[], [1020], [580, 830], [500, 300, 900, 400]])
def test_uncertain_sync_is_passthrough(lags):
    x = impulses(lags)
    plan = sync_plan(sync_events(x), len(x))
    assert plan["status"] == "unverified"
    np.testing.assert_array_equal(x[:, 2], align(x[:, 2], plan))


def test_drift():
    x = impulses([500, 530, 560, 590, 620, 650])
    plan = sync_plan(sync_events(x), len(x))
    assert plan["status"] == "drift"
    v = align(x[:, 2], plan)
    np.testing.assert_allclose(v[RATE::RATE], .5, atol=1e-6)


def test_mov_uses_only_iso_and_preserves_video(tmp_path):
    path = tmp_path/"in.mov"
    ffmpeg("-f", "lavfi", "-i", "color=size=64x64:rate=30:duration=2",
           "-f", "lavfi", "-i", "aevalsrc=0.8|0.8:s=48000:d=2",
           "-f", "lavfi", "-i", "aevalsrc=0.1:s=48000:d=2",
           "-f", "lavfi", "-i", "aevalsrc=0.2:s=48000:d=2",
           "-f", "lavfi", "-i", "aevalsrc=0.3:s=48000:d=2",
           "-map", 0, "-map", 1, "-map", 2, "-map", 3, "-map", 4,
           "-c:v", "mpeg4", "-c:a", "pcm_f32le", path)
    audio, info = read_take(path)
    assert info["frames"] == 2*RATE
    np.testing.assert_allclose(audio.mean(axis=0, dtype=float), [.1, .2, .3])
    wav = tmp_path/"out.wav"
    sf.write(wav, audio[:, :2], RATE, subtype="PCM_24")
    result = export(path, wav, video_fingerprint(path))
    with pytest.raises(ValueError, match="three"):
        read_take(result)


def test_reference_median_and_no_assumption_on_new_takes():
    x = impulses([1603, 1650, 1626])
    assert sync_plan(sync_events(x), len(x))["advance_samples"] == 1626
    y = impulses([12, 14, 13])
    assert sync_plan(sync_events(y), len(y))["advance_samples"] == 13


def test_preparation_preserves_pair_and_refuses_overwrite(monkeypatch, tmp_path):
    import pipeline
    x = impulses([101, 101])
    monkeypatch.setattr(pipeline, "read_take", lambda _: (x.copy(), {"frames": len(x)}))
    paths, timing, frames = pipeline.prepare(None, tmp_path/"job")
    assert timing["advance_samples"] == 101 and frames == len(x)
    for i, key in enumerate(("left", "right")):
        np.testing.assert_array_equal(sf.read(paths[key])[0], x[:, i])
    np.testing.assert_array_equal(np.flatnonzero(sf.read(paths["lav"])[0]), [RATE, 2*RATE])
    with pytest.raises(FileExistsError):
        pipeline.prepare(None, tmp_path/"job")
