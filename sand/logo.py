"""Draws the Sandgram logo (a planet of sand with a message tail) for the app icon."""
import json
import os
import shutil

import cv2
import numpy as np
from PIL import Image

S = 2048

def dots(im, x, y, light, radius):
    for X, Y, A, Q in zip(x, y, light, radius):
        cv2.circle(im, (int(X * 16), int(Y * 16)), int(Q * 16), float(A), -1, cv2.LINE_AA, 4)

def draw(small):
    rs = np.random.default_rng(4)
    im = np.zeros((S, S), np.uint8)
    c, n, q = S / 2, 2600 if small else 9000, 2.1 if small else 1
    a = rs.random(n * 3) * 6.283
    r = 0.30 * np.sqrt(rs.random(n * 3) ** 0.42)
    m = n // 5
    t = rs.random(m)
    w = (1 - t) ** 1.2 * 0.075
    X = np.r_[np.cos(a) * r, -0.17 - t * 0.13 + rs.normal(0, 1, m) * w * 0.5]
    Y = np.r_[np.sin(a) * r, 0.20 + t * 0.135 + rs.normal(0, 1, m) * w * 0.35]
    tilt, k = -0.30, n * 3
    b = rs.random(k) * 6.283
    R = 0.37 + np.abs(rs.normal(0, 0.042, k))
    u, v = np.cos(b) * R * 1.08, np.sin(b) * R * 0.27
    rx, ry = u * np.cos(tilt) - v * np.sin(tilt), u * np.sin(tilt) + v * np.cos(tilt)
    px, py = X * np.cos(-tilt) - Y * np.sin(-tilt), X * np.sin(-tilt) + Y * np.cos(-tilt)
    e = np.sqrt((px / 1.08) ** 2 + (py / 0.27) ** 2)
    keep = ~((py > 0) & (e > 0.325) & (e < 0.50))
    X, Y = X[keep], Y[keep]
    dots(im, c + X * S, c + Y * S, 120 + 135 * rs.random(len(X)), (1.9 + 2.6 * rs.random(len(X))) * q)
    ok = (v > 0) | (rx ** 2 + ry ** 2 > 0.312 ** 2)
    rx, ry = rx[ok], ry[ok]
    dots(im, c + rx * S, c + ry * S, 110 + 145 * rs.random(len(rx)), (1.8 + 2.4 * rs.random(len(rx))) * q)
    return im

def save_ios(folder):
    """Icon Composer document: white grains on black."""
    shutil.rmtree(folder)
    os.makedirs(os.path.join(folder, 'Assets'))
    grains = cv2.convertScaleAbs(cv2.resize(draw(False), (1024, 1024), interpolation=cv2.INTER_AREA), alpha=1.25)
    white = np.full_like(grains, 255)
    Image.fromarray(np.dstack([white, white, white, grains]), 'RGBA').save(os.path.join(folder, 'Assets', 'Sand.png'))
    layer = {'glass': False, 'image-name': 'Sand.png', 'name': 'Sand'}
    group = {'layers': [layer], 'shadow': {'kind': 'none', 'opacity': 0}, 'specular': False,
        'translucency': {'enabled': False, 'value': 0}}
    document = {'fill': {'solid': 'srgb:0.03922,0.03922,0.03922,1.00000'}, 'groups': [group],
        'supported-platforms': {'circles': ['watchOS'], 'squares': 'shared'}}
    json.dump(document, open(os.path.join(folder, 'icon.json'), 'w'), indent=2)
