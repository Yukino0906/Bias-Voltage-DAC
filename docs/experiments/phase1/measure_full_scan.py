#!/usr/bin/env python3
"""Measure the default timing of bias2ch_seq mode=1 (one deterministic run).

Input CSV has one header row and finite numeric samples. Default headers:
time,VA,VB with time in seconds and both outputs in volts. Set --time-unit
and --voltage-unit for other scales. For separate ViVA X/Y pairs, e.g.:
  python measure_full_scan.py run.csv --time-a "/VA X" --va "/VA Y" \
      --time-b "/VB X" --vb "/VB Y" --out scan.json

Output JSON contains all 30 writes plus four code-sorted transfer curves.
The turnaround sample is shared by the two passes for each channel. The
hold-minus-track estimate includes 250 ns after opening and 50 ns of tracking
before opening. It can include settling and drift. Use --hold-only for held
transfers when the export does not resolve the tracking samples. This measures
the same 250 ns hold age and omits all track and hold-minus-track fields.
Confirm the default timing and mode used for the exported simulation.
"""
import argparse
import csv
import json
import math
import sys
from array import array
from bisect import bisect_left
from pathlib import Path


def read_traces(args):
    time_scale = {"s": 1e6, "ms": 1e3, "us": 1.0, "ns": 1e-3}[args.time_unit]
    voltage_scale = {"V": 1.0, "mV": 1e-3, "uV": 1e-6}[args.voltage_unit]
    columns = [(args.time_a or args.time, args.va), (args.time_b or args.time, args.vb)]
    traces = [(array("d"), array("d")) for _ in columns]
    if args.va == args.vb or {args.va, args.vb} & {pair[0] for pair in columns}:
        raise ValueError("Select different voltage columns and separate time columns.")
    with args.input.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = [name.strip() for name in next(reader, [])]
        for name in {name for pair in columns for name in pair}:
            if header.count(name) != 1:
                raise ValueError(f"Expected exactly one column {name!r}. Headers: {header}")
        indices = [(header.index(t), header.index(v)) for t, v in columns]
        for row in reader:
            if not any(cell.strip() for cell in row):
                continue
            if len(row) != len(header):
                raise ValueError(f"Wrong column count on CSV line {reader.line_num}.")
            for (ti, vi), (times, volts) in zip(indices, traces):
                x, y = row[ti].strip(), row[vi].strip()
                if not x and not y:
                    continue  # Padding at the end of an independent X/Y series.
                try:
                    t, v = float(x) * time_scale, float(y) * voltage_scale
                except ValueError:
                    raise ValueError(f"Invalid numeric pair for {header[vi]} on line {reader.line_num}.") from None
                if not math.isfinite(t) or not math.isfinite(v):
                    raise ValueError(f"Nonfinite sample on line {reader.line_num}.")
                if times and t <= times[-1]:
                    if t == times[-1] and v == volts[-1]:
                        continue
                    raise ValueError(f"Time must increase in {header[ti]} (line {reader.line_num}).")
                times.append(t)
                volts.append(v)
    return traces


def sample(trace, target, begin, end):
    """Interpolate only between two saved points inside the same phase."""
    times, volts = trace
    i = bisect_left(times, target)
    for j in (i, i - 1):
        if 0 <= j < len(times) and abs(times[j] - target) <= 1e-10:
            return volts[j]
    if i == 0 or i == len(times) or times[i - 1] <= begin or times[i] >= end:
        raise ValueError(f"Missing same-phase data bracketing {target:g} us. Export denser data.")
    ratio = (target - times[i - 1]) / (times[i] - times[i - 1])
    return volts[i - 1] + ratio * (volts[i] - volts[i - 1])


def transfer(run, low, lsb):
    ordered = sorted(run, key=lambda row: row["code"])
    v = [row["hold_V"] for row in ordered]
    span = v[7] - v[0]
    fit = span / 7
    step = [b - a for a, b in zip(v, v[1:])]
    dnl = [s / lsb - 1 for s in step]
    inl = [(y - v[0] - k * fit) / fit for k, y in enumerate(v)] if fit > 0 else None
    return {
        "slots_by_code_0_to_7": [row["slot"] for row in ordered],
        "held_V_by_code_0_to_7": v,
        "offset_V": v[0] - low,
        "endpoint_gain_error_V": span - 7 * lsb,
        "gain_error_percent_of_ideal_endpoint_span": 100 * (span / (7 * lsb) - 1),
        "min_step_V": min(step),
        "strictly_increasing": min(step) > 0,
        "DNL_native_LSB_by_step_0_to_6": dnl,
        "max_abs_DNL_native_LSB": max(abs(x) for x in dnl),
        "endpoint_INL_fit_LSB_by_code_0_to_7": inl,
        "max_abs_endpoint_INL_fit_LSB": max(abs(x) for x in inl) if inl else None,
    }


def measure(traces, low, high, hold_only=False):
    if not all(map(math.isfinite, (low, high))) or high <= low:
        raise ValueError("Require finite Vu > Vl in volts.")
    lsb = (high - low) / 8
    writes = []
    for slot in range(30):
        channel = slot % 2
        index = slot // 2
        level = min(index, 14 - index)
        code = 7 - level if channel else level
        base = 2.0 * slot
        if not hold_only:
            track = sample(traces[channel], base + 1.45, base + 0.501, base + 1.5)
        hold = sample(traces[channel], base + 1.75, base + 1.501, base + 2.1)
        target = low + code * lsb
        write = {
            "slot": slot, "channel": "AB"[channel], "code": code,
            "hold_time_us": base + 1.75, "target_V": target, "hold_V": hold,
            "hold_minus_ideal_uV": (hold - target) * 1e6,
            "abs_hold_error_uV": abs(hold - target) * 1e6,
        }
        if not hold_only:
            write.update(track_time_us=base + 1.45, track_V=track,
                         hold_minus_track_uV=(hold - track) * 1e6)
        writes.append(write)
    curves = {}
    for index, (first, second) in enumerate((("ascending", "descending"), ("descending", "ascending"))):
        branch = writes[index::2]
        curves["AB"[index] + "_" + first] = transfer(branch[:8], low, lsb)
        curves["AB"[index] + "_" + second] = transfer(branch[7:], low, lsb)
    results = {"mode": 1, "Vl_V": low, "Vu_V": high, "native_LSB_V": lsb,
               "writes": writes, "held_transfer": curves}
    if hold_only:
        results["measurement_scope"] = "hold_only"
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path)
    ap.add_argument("--out", type=Path, help="JSON output file (default stdout)")
    ap.add_argument("--hold-only", action="store_true",
                    help="measure only held voltages at 250 ns after opening")
    ap.add_argument("--time", default="time", help="shared time column")
    ap.add_argument("--time-a", help="independent time column for VA")
    ap.add_argument("--time-b", help="independent time column for VB")
    ap.add_argument("--va", default="VA", help="channel A voltage column")
    ap.add_argument("--vb", default="VB", help="channel B voltage column")
    ap.add_argument("--time-unit", choices=("s", "ms", "us", "ns"), default="s")
    ap.add_argument("--voltage-unit", choices=("V", "mV", "uV"), default="V")
    ap.add_argument("--vl", type=float, default=0.0, help="lower reference in volts")
    ap.add_argument("--vu", type=float, default=1.0, help="upper reference in volts")
    args = ap.parse_args()
    try:
        if args.out and args.out.resolve() == args.input.resolve():
            raise ValueError("Select an output file distinct from the input.")
        results = measure(read_traces(args), args.vl, args.vu, hold_only=args.hold_only)
        results["source_csv"] = str(args.input)
        encoded = json.dumps(results, indent=2, allow_nan=False)
        if args.out:
            args.out.write_text(encoded + "\n", encoding="utf-8")
        else:
            print(encoded)
    except (ValueError, OSError, csv.Error) as err:
        sys.exit(f"Measurement failed: {err}")


if __name__ == "__main__":
    main()
