#!/usr/bin/env python3
"""Offline motion-compensated Y4M 2x control. No proprietary assets or acceleration."""
import argparse
import json
import sys
import time
from fractions import Fraction

MAX_PIXELS = 1920 * 1080
FRAME_MARKER = b"FRAME\n"

def header(stream):
    line = stream.readline(512)
    if not line.endswith(b"\n"):
        raise ValueError("missing or oversized Y4M header")
    magic, *tokens = line.decode("ascii").split()
    tags = {x[0]: x[1:] for x in tokens}
    if (magic != "YUV4MPEG2" or len(tags) != len(tokens) or
        tags.get("I") != "p" or tags.get("C") not in {"420", "420jpeg", "420mpeg2", "420paldv"}):
        raise ValueError("expected non-interlaced 8-bit YUV420 Y4M")
    w, h = int(tags["W"]), int(tags["H"])
    if w < 16 or h < 16 or w % 2 or h % 2 or w * h > MAX_PIXELS:
        raise ValueError("unsupported frame size")
    num, den = (int(v) for v in tags["F"].split(":"))
    if not (0 < num <= 1_000_000 and 0 < den <= 1_000_000):
        raise ValueError("unsupported frame rate")
    r = Fraction(num * 2, den)
    out = [f"F{r.numerator}:{r.denominator}" if t.startswith("F") else t for t in tokens]
    return w, h, (" ".join([magic, *out]) + "\n").encode("ascii")

def read_frame(stream, n):
    mark = stream.readline(128)
    if not mark:
        return None
    if mark != FRAME_MARKER:
        raise ValueError("invalid or tagged frame marker")
    data = stream.read(n)
    if len(data) != n:
        raise ValueError("truncated frame payload")
    return data

def motion(a, b, w, h, radius):
    step = max(2, min(w, h) // 48)
    pts = [(x, y*w) for y in range(radius, h-radius, step) for x in range(radius, w-radius, step)]
    best = min((sum(abs(a[row+x] - b[row+x+dy*w+dx]) for x,row in pts),
                abs(dx)+abs(dy), dx, dy)
               for dy in range(-radius, radius+1) for dx in range(-radius, radius+1))
    return best[2], best[3], best[0] / len(pts)

def plane(a, b, w, h, dx, dy):
    out = bytearray(w*h)
    ax, ay = dx // 2, dy // 2
    bx, by = dx-ax, dy-ay
    for y in range(h):
        ya, yb = (y-ay)*w, (y+by)*w
        oka, okb = 0 <= y-ay < h, 0 <= y+by < h
        for x in range(w):
            aa, bb = oka and 0 <= x-ax < w, okb and 0 <= x+bx < w
            i = y*w+x
            out[i] = ((a[ya+x-ax] + b[yb+x+bx] + 1)//2 if aa and bb else
                      a[ya+x-ax] if aa else b[yb+x+bx] if bb else a[i])
    return bytes(out)

def median_frame(a,b,w,h,radius,cut):
    y, uv = w*h, w*h//4
    dx,dy,mae = motion(a,b,w,h,radius)
    if mae > cut:
        return a, True
    return (plane(a[:y],b[:y],w,h,dx,dy)
            +plane(a[y:y+uv],b[y:y+uv],w//2,h//2,round(dx/2),round(dy/2))
            +plane(a[y+uv:],b[y+uv:],w//2,h//2,round(dx/2),round(dy/2))), False

def run(src,dst, radius=4, cut=28):
    w,h,new_header = header(src)
    if not (0 <= radius <= min(8,(min(w,h)-2)//2) and 0 <= cut <= 255):
        raise ValueError("invalid motion radius or cut threshold")
    n = w*h*3//2
    a = read_frame(src,n)
    if a is None:
        raise ValueError("no frames")
    dst.write(new_header)
    count,cuts,total,maximum = 0,0,0,0
    while a is not None:
        b = read_frame(src,n)
        dst.write(FRAME_MARKER+a)
        if b is None:
            mid = a  # Preserve source duration in constant-rate output.
        else:
            before = time.perf_counter_ns()
            mid,sc = median_frame(a,b,w,h,radius,cut)
            dt = time.perf_counter_ns()-before
            cuts += sc
            total += dt
            maximum = max(maximum,dt)
        dst.write(FRAME_MARKER+mid)
        count += 1
        a = b
    return {"backend":"cpu-reference","input_frames":count,"output_frames":2*count,
            "cut_holds":cuts,"interpolation_ns_total":total,"interpolation_ns_max":maximum}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--radius",type=int,default=4)
    p.add_argument("--cut",type=int,default=28)
    args=p.parse_args()
    try:
        stats=run(sys.stdin.buffer,sys.stdout.buffer,args.radius,args.cut)
        sys.stdout.buffer.flush()
        print(json.dumps(stats),file=sys.stderr)
    except (ValueError,KeyError,UnicodeError,OSError) as e:
        p.exit(2,f"interpolation failed: {e}\n")

if __name__ == "__main__":
    main()
