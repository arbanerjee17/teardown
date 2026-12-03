from hand_tracker import dist

def hand_size(pts):
    return dist(pts[0], pts[9])            # wrist to middle knuckle

def is_pinch(pts):
    return dist(pts[4], pts[8]) < 0.35 * hand_size(pts)   # scales with hand size

def is_fist(pts):
    return all(dist(pts[t], pts[0]) < dist(pts[p], pts[0])
               for t, p in [(8, 6), (12, 10), (16, 14), (20, 18)])

def pinch_point(pts):
    return ((pts[4][0] + pts[8][0]) // 2, (pts[4][1] + pts[8][1]) // 2)