"""Burn Korean subtitles / overlays into STR v3 movies (in-place, same sector budget)."""
import sys, os, io, struct, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strinfo as S, mdec as MD, mdecimg as MI
from cdecc import fix_sector_mode2form1
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_dilation

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SEC = 2352; DATA = 24; VHDR = 32; PAY = 2016


CH = [0]


def frame_sectors(f, lba, nsec):
    cur = []; info = None; buf = bytearray()
    f.seek(lba * SEC)
    for i in range(nsec):
        s = f.read(SEC)
        if len(s) < SEC: break
        if not (s[DATA:DATA + 4] == bytes([0x60, 1, 1, 0x80])): continue
        h = S.vhdr(s)
        if h['cur'] == 0:
            if info is not None and cur: yield cur, info, bytes(buf)
            cur = []; info = h; buf = bytearray()
        if info is None: continue
        cur.append(i); buf += s[DATA + VHDR:DATA + VHDR + PAY]
    if info is not None and cur: yield cur, info, bytes(buf)


QS = []
CL = {k: len(v) + 1 for k, v in MD.ENC.items()}


def bits(blocks):
    n = 74
    for b in blocks:
        n += 12
        for r, l, e in b['ac']: n += 22 if e else CL.get((r, abs(l)), 22)
    return n


def requant(b, q, q2):
    if q == q2: return b
    ac = []; z = 0
    for r, l, e in b['ac']:
        z += r; a = int(abs(l) * q / q2 + .45)
        if a: ac.append((z, a if l > 0 else -a, 0)); z = 0
        else: z += 1
    return dict(dc=b['dc'], ac=ac)


def build_bs(blocks, qscale, nmb):
    return MD.encode_blocks(blocks, qscale, 2)


def font(name, size):
    return ImageFont.truetype(os.path.join(ROOT, name), size)


def text_mask(W, H, items):
    """items: list of (text, x_center, y_center, size, fontname). Returns fill, outline masks."""
    fill = Image.new('L', (W, H), 0); out = Image.new('L', (W, H), 0)
    df = ImageDraw.Draw(fill); do = ImageDraw.Draw(out)
    for t, cx, cy, sz, fn in items:
        f = font(fn, sz)
        if 'Galmuri' in fn:
            df.fontmode = '1'; do.fontmode = '1'
        else:
            df.fontmode = 'L'; do.fontmode = 'L'
        df.text((cx, cy), t, font=f, fill=255, anchor='mm')
        do.text((cx, cy), t, font=f, fill=255, anchor='mm', stroke_width=2, stroke_fill=255)
    return np.asarray(fill, float) / 255, np.asarray(out, float) / 255


def process(binp, lba, nsec, w, h, events, log=print, ch=0):
    CH[0] = ch
    """events: list of dict(f0,f1, items=[...], box=(x0,y0,x1,y1) or None, boxcolor)"""
    mbw, mbh = (w + 15) // 16, (h + 15) // 16; nmb = mbw * mbh
    fh = open(binp, 'r+b')
    frames = list(frame_sectors(fh, lba, nsec))
    cache = {}
    done = 0; over = 0
    for fi, (secs, info, buf) in enumerate(frames):
        evs = [e for e in events if e['f0'] <= fi < e['f1']]
        if not evs: continue
        hd, bl = MD.decode_frame(buf, nmb * 6)
        q = hd['qscale']
        img = MI.decode_image(bl, mbw * 16, mbh * 16, q).astype(np.float64)
        touched = np.zeros((mbh, mbw), bool)
        for e in evs:
            if e.get('erase') is not None:  # 화면에 박힌 원래 글자 지우기
                import cv2
                m = e['erase']
                img = cv2.inpaint(np.clip(img, 0, 255).astype(np.uint8), m.astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA).astype(np.float64)
                ys, xs = np.where(m)
                touched[ys.min() // 16:ys.max() // 16 + 1, xs.min() // 16:xs.max() // 16 + 1] = True
            if e.get('box'):
                x0, y0, x1, y1 = e['box']
                al = e.get('boxalpha', 1.0)
                img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - al) + np.array(e.get('boxcolor', (0, 0, 0)), float) * al
                touched[y0 // 16:(y1 - 1) // 16 + 1, x0 // 16:(x1 - 1) // 16 + 1] = True
            key = id(e)
            if key not in cache:
                cache[key] = text_mask(mbw * 16, mbh * 16, e['items'])
            fill, outl = cache[key]
            if e.get('alpha'):
                a = e['alpha'](fi); fill = fill * a; outl = outl * a
            img = img * (1 - outl[..., None]) + np.array(e.get('outline', (0, 0, 0)), float) * outl[..., None]
            img = img * (1 - fill[..., None]) + np.array(e.get('color', (255, 255, 255)), float) * fill[..., None]
            ys, xs = np.where(outl > 0)
            if len(ys):
                touched[ys.min() // 16:ys.max() // 16 + 1, xs.min() // 16:xs.max() // 16 + 1] = True
        comp = np.clip(img, 0, 255).astype(np.uint8)
        tmbs = [(my, mx) for my in range(mbh) for mx in range(mbw) if touched[my, mx]]
        budget = len(secs) * PAY
        nb = None; ts = {}
        for my, mx in tmbs: ts[(mx * mbh + my) * 6] = (my, mx)
        def make(q2, td, tc):
            o = [requant(x, q, q2) for x in bl]
            for i, (my, mx) in ts.items():
                o[i:i + 6] = MI.encode_macroblock(comp[my * 16:my * 16 + 16, mx * 16:mx * 16 + 16], q2, td, tc)
            return o
        for (td, tc) in ((0, 64), (1, 40), (2, 20)):
            lo, hi = q, min(q + 40, 63); good = None
            o = make(lo, td, tc)
            if bits(o) <= budget * 8 - 160: good = (lo, o)
            else:
                lim = min(q * 4 + 4, 60) if td < 2 else 60
                o = make(lim, td, tc)
                if bits(o) <= budget * 8 - 160:
                    good = (lim, o); lo += 1; hi = lim - 1
                    while lo <= hi:
                        m = (lo + hi) // 2; o = make(m, td, tc)
                        if bits(o) <= budget * 8 - 160: good = (m, o); hi = m - 1
                        else: lo = m + 1
            if good:
                nb = MD.encode_blocks(good[1], good[0], 2); QS.append(good[0] - q)
                if len(nb) > budget: nb = None; continue
                break
        if nb is None:
            over += 1; continue
        for k, si in enumerate(secs):
            fh.seek((lba + si) * SEC); s = bytearray(fh.read(SEC))
            chunk = nb[k * PAY:(k + 1) * PAY]; chunk = chunk + bytes(PAY - len(chunk))
            s[DATA + VHDR:DATA + VHDR + PAY] = chunk
            struct.pack_into('<I', s, DATA + 12, len(nb))
            s[DATA + 0x14:DATA + 0x1C] = nb[:8]
            fix_sector_mode2form1(s)
            fh.seek((lba + si) * SEC); fh.write(s)
        done += 1
    fh.close()
    return done, over


def frame_dump(binp, lba, nsec, w, h, fi_list, out, ch=0):
    CH[0] = ch
    mbw, mbh = (w + 15) // 16, (h + 15) // 16
    f = open(binp, 'rb'); ims = []
    for fi, (secs, info, buf) in enumerate(frame_sectors(f, lba, nsec)):
        if fi in fi_list:
            hd, bl = MD.decode_frame(buf, mbw * mbh * 6)
            ims.append(Image.fromarray(np.clip(MI.decode_image(bl, mbw * 16, mbh * 16, hd['qscale']), 0, 255).astype(np.uint8)))
    W = sum(i.size[0] for i in ims); c = Image.new('RGB', (W, ims[0].size[1])); x = 0
    for i in ims: c.paste(i, (x, 0)); x += i.size[0]
    c.save(out)
