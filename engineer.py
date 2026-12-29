"""Open implementation points. Keep creative audio processing in the DAW."""


def calibrate(inputs, timing, profile):
    """Return a serializable gain and automation plan with measurement evidence."""
    raise NotImplementedError("Define and implement the per-take calibration method")


def bounce(inputs, plan, profile, destination):
    """Run an isolated session, print stereo PCM24 and close owned resources."""
    raise NotImplementedError("Connect the reusable session and render engine")


def verify(master, plan, profile, expected_frames):
    """Check audio, timing and loudness. Raise on failure, return JSON metrics."""
    raise NotImplementedError("Implement audio acceptance checks before picture export")
