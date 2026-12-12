"""Offline reference for manual LCD rectification. No camera or LIVE claims."""
import cv2 as cv
import numpy as np


def rectify(frame, corners, size):
    """TL,TR,BR,BL normalized in the oriented unmirrored input frame."""
    if not isinstance(frame, np.ndarray) or frame.ndim not in (2, 3) or min(frame.shape[:2]) < 2:
        raise ValueError('invalid frame')
    q = np.asarray(corners, dtype=np.float64)
    if q.shape != (4, 2) or not np.isfinite(q).all() or np.any(q < 0) or np.any(q > 1):
        raise ValueError('invalid normalized corners')
    if len(size) != 2 or any(type(n) is not int or not 2 <= n <= 2048 for n in size):
        raise ValueError('invalid output size')
    h, w = frame.shape[:2]
    q = (q * [w - 1, h - 1]).astype(np.float32)
    edges = np.roll(q, -1, axis=0) - q
    nxt = np.roll(edges, -1, axis=0)
    cross = edges[:, 0] * nxt[:, 1] - edges[:, 1] * nxt[:, 0]
    if np.any(cross <= 0) or cv.contourArea(q) < 16 or min(np.linalg.norm(edges, axis=1)) < 4:
        raise ValueError('nonconvex, reversed or tiny ROI')
    ow, oh = size
    dst = np.float32([[0, 0], [ow-1, 0], [ow-1, oh-1], [0, oh-1]])
    H = cv.getPerspectiveTransform(q, dst)
    if not np.isfinite(H).all() or abs(np.linalg.det(H)) < 1e-12:
        raise ValueError('invalid transform')
    return cv.warpPerspective(frame, H, (ow, oh), flags=cv.INTER_LINEAR)


def rectify_many(frame, regions):
    """Independent outputs and errors; one bad panel must not stop another."""
    results = {}
    for key, corners, size in regions:
        if not isinstance(key, str) or not key or key in results:
            raise ValueError('missing or duplicate panel ID')
        try:
            results[key] = (rectify(frame, corners, size), None)
        except (ValueError, TypeError, cv.error) as exc:
            results[key] = (None, str(exc))
    return results


def self_test():
    frame = np.zeros((720, 1280, 3), np.uint8)
    a = np.full((120, 120, 3), (30, 180, 90), np.uint8)
    b = np.full((48, 160, 3), (180, 50, 20), np.uint8)
    a[35:85, 35:85] = (220, 210, 30)
    b[12:36, 40:120] = (20, 230, 200)
    qa = np.float32([[180, 160], [400, 120], [420, 390], [150, 410]])
    qb = np.float32([[680, 250], [1120, 300], [1100, 430], [650, 400]])
    for src, q in [(a, qa), (b, qb)]:
        h, w = src.shape[:2]
        H = cv.getPerspectiveTransform(np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]]), q)
        warped = cv.warpPerspective(src, H, (1280, 720))
        mask = cv.warpPerspective(np.full((h,w),255,np.uint8), H, (1280,720), flags=cv.INTER_NEAREST)
        frame[mask > 0] = warped[mask > 0]
    qa = qa / [1279, 719]
    qb = qb / [1279, 719]
    count = 0
    def check(name, ok):
        nonlocal count
        assert ok, name
        count += 1
        print('PASS', name)
    def rejected(q, size=(120,120)):
        try:
            rectify(frame, q, size)
        except ValueError:
            return True
        return False
    original = frame.copy()
    r = rectify_many(frame, [('A', qa, (120,120)), ('B', qb, (160,48)), ('bad', qa[[0,2,1,3]], (120,120))])
    check('square shape', r['A'][0].shape == a.shape)
    check('wide shape', r['B'][0].shape == b.shape)
    for key, expected in [('A', a), ('B', b)]:
        error = np.abs(r[key][0][3:-3,3:-3].astype(float) - expected[3:-3,3:-3]).mean()
        print(key, 'interior MAE', round(error, 3))
        check(key+' rectification MAE < 3', error < 3)
    check('bad panel isolated', r['bad'][0] is None and r['A'][1] is None and r['B'][1] is None)
    check('source unchanged', np.array_equal(frame, original))
    check('reversed rejected', rejected(qa[::-1]))
    check('duplicate corners rejected', rejected(qa[[0,0,2,3]]))
    check('out of bounds rejected', rejected(qa+2))
    check('nonfinite rejected', rejected(qa*np.nan))
    check('tiny ROI rejected', rejected(qa*.0001))
    check('oversized output rejected', rejected(qa,(3000,120)))
    try:
        rectify_many(frame,[('A',qa,(120,120)),('A',qb,(160,48))])
        duplicate = False
    except ValueError:
        duplicate = True
    check('duplicate panel ID rejected', duplicate)
    print(f'{count} checks passed; OpenCV {cv.__version__}; NumPy {np.__version__}')


if __name__ == '__main__':
    self_test()
