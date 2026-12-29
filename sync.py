"""Estimate and compensate lav delay from repeated transient matches."""
import math
import numpy as np

RATE = 48_000


def db(amplitude):
    return round(20 * math.log10(amplitude), 5) if amplitude else None


def rms(x):
    return float(np.sqrt(np.mean(np.square(x, dtype=np.float64))))


def impulsive_peaks(x):
    """Isolated, short peaks with a quiet lead-in and a rapid decay."""
    step = RATE // 500
    blocks = x[:len(x)//step*step].reshape(-1, step)
    power = np.r_[0., np.cumsum(np.sum(blocks**2, axis=1), dtype=float)]
    peak = np.max(np.abs(blocks), axis=1)
    i = np.arange(55, len(peak)-45)

    def level(a, b):
        return np.sqrt(np.maximum(0, power[b]-power[a]) / ((b-a)*step))

    hits = i[(peak[i] > .003) & (peak[i] > 16*level(i-50, i-5))
             & (peak[i] > 8*level(i+10, i+40))]
    return np.array([int(j*step + abs(blocks[j]).argmax()) for j in hits
                     if peak[j-5:j+10].argmax() == 5], dtype=int)


def sync_events(x):
    left, right, voice = [impulsive_peaks(v) for v in x.T]
    events = []
    for l in left:
        r = right[abs(right-l) <= .004*RATE]
        if len(r) != 1:
            continue
        mid = int(round((l+r[0])/2))
        v = voice[abs(voice-mid) <= .18*RATE]
        if len(v) != 1 or np.sum(abs(left-v[0]) <= .185*RATE) != 1:
            continue
        pair = x[mid-240:mid+1200, :2]
        events.append(dict(time_s=round(mid/RATE, 6), lag_samples=int(v[0]-mid),
                           lr_samples=int(l-r[0]),
                           left_minus_right_db=db(rms(pair[:, 0])/rms(pair[:, 1]))))
    return events


def sync_plan(events, frames):
    """Require repeated agreement. Only model drift with independent support."""
    plan = dict(status="unverified", advance_samples=0, rate=0., anchors=events)
    if len(events) < 2:
        return plan
    t = np.array([e["time_s"]*RATE for e in events])
    y = np.array([e["lag_samples"] for e in events])
    if np.ptp(y) <= .0025*RATE:
        plan.update(status="constant", advance_samples=round(float(np.median(y))))
    elif len(t) >= 4 and np.ptp(t) >= .6*frames and np.min(np.diff(t)) > .2*RATE:
        slope, offset = np.polyfit(t, y, 1)
        if abs(slope) < .001 and np.max(abs(y-offset-slope*t)) < .001*RATE:
            plan.update(status="drift", advance_samples=round(float(offset)), rate=float(slope))
    return plan


def align(x, plan):
    k = plan["advance_samples"]
    out = np.zeros_like(x)
    if plan["rate"]:
        # Linear fractional delay is applied only to the lavalier.
        pos = np.arange(len(x))
        out[:] = np.interp(pos*(1+plan["rate"])+k, pos, x, left=0, right=0)
    elif abs(k) < len(x):
        out[max(-k, 0):len(x)-max(k, 0)] = x[max(k, 0):len(x)+min(k, 0)]
    return out
