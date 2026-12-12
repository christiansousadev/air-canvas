import cv2
import numpy as np
from math import dist, pi


def distance(point, a, b):
    v = np.subtract(b, a)
    t = np.dot(np.subtract(point, a), v) / max(1, np.dot(v, v))
    return dist(point, np.add(a, v * np.clip(t, 0, 1)))


def recognize(points):
    if len(points) < 2:
        return None
    a, b = points[0], points[-1]
    if dist(a, b) >= 40 and max(distance(p, a, b) for p in points) <= 4:
        return "linha", [a, b]
    if dist(a, b) > 12:
        return None
    data = np.asarray(points, dtype=np.float32)
    length = cv2.arcLength(data, True)
    if not length:
        return None
    poly = cv2.approxPolyDP(data, 0.02 * length, True).reshape(-1, 2)
    if len(poly) == 4 and cv2.isContourConvex(poly):
        edges = np.roll(poly, -1, axis=0) - poly
        units = edges / np.linalg.norm(edges, axis=1)[:, None]
        if np.max(abs(np.sum(units * np.roll(units, -1, axis=0), axis=1))) <= 0.17365:
            return "retangulo", poly.tolist() + [poly[0].tolist()]
    x, y, w, h = cv2.boundingRect(data)
    if 0.9 <= w / h <= 1.1 and 4 * pi * cv2.contourArea(data) / length**2 > 0.90:
        return "circulo", [(x, y), (x + w - 1, y + h - 1)]
    return None
