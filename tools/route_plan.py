#!/usr/bin/env python3
"""Complete Hand-Directed + Fast Incremental 2-Layer Grid A* Route Plan."""
import heapq
import math

OX, OY = 100.0, 100.0
STEP = 0.40
GX_N = int(79.0 / STEP) + 1
GY_N = int(59.0 / STEP) + 1


def pt(x, y):
    return (round(OX + x, 4), round(OY + y, 4))


def _g2w(gx, gy):
    return (round(OX + 0.5 + STEP * gx, 4), round(OY + 0.5 + STEP * gy, 4))


def _w2g(x, y):
    gx = max(0, min(GX_N - 1, int(round((x - OX - 0.5) / STEP))))
    gy = max(0, min(GY_N - 1, int(round((y - OY - 0.5) / STEP))))
    return gx, gy


def _ortho_paths(a, b):
    """Fast 1-bend, 2-bend, and U-bend Manhattan/45-deg candidates."""
    x0, y0 = a
    x1, y1 = b
    if abs(x0 - x1) < 1e-4 or abs(y0 - y1) < 1e-4:
        yield [a, b]
        return
    dx, dy = x1 - x0, y1 - y0
    s = min(abs(dx), abs(dy))
    if s > 0.4:
        sx = 1 if dx > 0 else -1
        sy = 1 if dy > 0 else -1
        if abs(dx) >= abs(dy):
            yield [a, (round(x0 + sx * (abs(dx) - s), 4), y0), b]
            yield [a, (round(x0 + sx * s, 4), y1), b]
        else:
            yield [a, (x0, round(y0 + sy * (abs(dy) - s), 4)), b]
            yield [a, (x1, round(y0 + sy * s, 4)), b]
    yield [a, (x1, y0), b]
    yield [a, (x0, y1), b]
    mx, my = round((x0 + x1) / 2, 4), round((y0 + y1) / 2, 4)
    yield [a, (mx, y0), (mx, y1), b]
    yield [a, (x0, my), (x1, my), b]
    for d in (1.5, -1.5, 2.8, -2.8):
        yield [a, (x0, round(y0 + d, 4)), (x1, round(y0 + d, 4)), b]
        yield [a, (round(x0 + d, 4), y0), (round(x0 + d, 4), y1), b]


def _path_ok(r, layer, w, pts, net):
    for a, b in zip(pts, pts[1:]):
        if a != b and r.seg_problem(a, b, net, w, layer) is not None:
            return False
    return True


def _simplify_grid_pts(pts):
    if len(pts) <= 2:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        ax, ay = out[-1]
        bx, by = pts[i]
        cx, cy = pts[i + 1]
        if abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) < 1e-6:
            continue
        out.append((bx, by))
    out.append(pts[-1])
    return out


class GridRouter:
    """Fast incremental 0.40 mm grid A* always verified against exact Shapely checks."""
    def __init__(self, r):
        self.r = r
        self.occ = [bytearray(GX_N * GY_N), bytearray(GX_N * GY_N)]
        self.pad_cells = [{}, {}]
        self.synced_count = 0
        self._build_base_grid()

    def _idx(self, gx, gy):
        return gy * GX_N + gx

    def _build_base_grid(self):
        r = self.r
        for gy in range(GY_N):
            wy = OY + 0.5 + STEP * gy
            for gx in range(GX_N):
                wx = OX + 0.5 + STEP * gx
                idx = self._idx(gx, gy)
                if wx - OX < 0.55 or (OX + 80.0) - wx < 0.55 or wy - OY < 0.55 or (OY + 60.0) - wy < 0.55:
                    self.occ[0][idx] = 1
                    self.occ[1][idx] = 1
                    continue
                if 28.0 <= (wx - OX) <= 52.0 and (wy - OY) < 1.3:
                    self.occ[0][idx] = 1
                    self.occ[1][idx] = 1
                    continue
                # Keep B.Cu continuous inside Analog Quiet Zone
                if 52.0 <= (wx - OX) <= 78.0 and 4.0 <= (wy - OY) <= 22.0:
                    self.occ[1][idx] = 1
                for _, hx, hy, hr, _ in r.hardware:
                    if math.hypot(wx - hx, wy - hy) < hr + 0.35:
                        self.occ[0][idx] = 1
                        self.occ[1][idx] = 1
                        break

    def _mark_box(self, layer_idx, x0, y0, x1, y1, net, pad=0.14):
        gx0 = max(0, int(math.floor((x0 - pad - OX - 0.5) / STEP)))
        gx1 = min(GX_N - 1, int(math.ceil((x1 + pad - OX - 0.5) / STEP)))
        gy0 = max(0, int(math.floor((y0 - pad - OY - 0.5) / STEP)))
        gy1 = min(GY_N - 1, int(math.ceil((y1 + pad - OY - 0.5) / STEP)))
        for gy in range(gy0, gy1 + 1):
            for gx in range(gx0, gx1 + 1):
                c = (gx, gy)
                prev = self.pad_cells[layer_idx].get(c)
                if prev is None:
                    self.pad_cells[layer_idx][c] = net
                elif prev != net:
                    self.pad_cells[layer_idx][c] = "__MIXED__"

    def sync_incremental(self):
        items = self.r.items
        n = len(items)
        for i in range(self.synced_count, n):
            it = items[i]
            x0, y0, x1, y1 = it["bounds"]
            net = it["net"]
            if "F.Cu" in it["layers"]:
                self._mark_box(0, x0, y0, x1, y1, net, pad=0.14)
            if "B.Cu" in it["layers"]:
                self._mark_box(1, x0, y0, x1, y1, net, pad=0.14)
        self.synced_count = n

    def can_use(self, li, gx, gy, net):
        idx = self._idx(gx, gy)
        if self.occ[li][idx]:
            return False
        owner = self.pad_cells[li].get((gx, gy))
        return owner is None or owner == net

    def find_path(self, a, b, net, w, via_size=0.6, via_drill=0.3, allow_bcu=True):
        self.sync_incremental()
        r = self.r
        w_esc = min(w, 0.20)

        def entry_nodes(xy):
            # First test clean perpendicular axis stubs around xy (essential for 0.5/0.65 mm ICs)
            found = []
            seen_cells = set()
            for dx, dy in ((0, 0), (-1.4, 0), (1.4, 0), (0, -1.4), (0, 1.4),
                           (-0.9, 0), (0.9, 0), (0, -0.9), (0, 0.9),
                           (-2.2, 0), (2.2, 0), (0, -2.2), (0, 2.2)):
                px, py = round(xy[0] + dx, 4), round(xy[1] + dy, 4)
                gx, gy = _w2g(px, py)
                wpt = _g2w(gx, gy)
                for li, lname in ((0, "F.Cu"), (1, "B.Cu")):
                    if li == 1 and not allow_bcu:
                        continue
                    if (li, gx, gy) in seen_cells or not self.can_use(li, gx, gy, net):
                        continue
                    # Check 2-step L escape (xy -> (px, py) -> wpt)
                    pts_esc = [xy, (px, py), wpt] if (dx or dy) else [xy, wpt]
                    if _path_ok(r, lname, w_esc, pts_esc, net):
                        seen_cells.add((li, gx, gy))
                        found.append((li, gx, gy, pts_esc))
                if len(found) >= 4:
                    return found
            for rad in range(1, 8):
                for dy in range(-rad, rad + 1):
                    for dx in range(-rad, rad + 1):
                        if max(abs(dx), abs(dy)) != rad:
                            continue
                        gx0, gy0 = _w2g(xy[0], xy[1])
                        gx, gy = gx0 + dx, gy0 + dy
                        if not (0 <= gx < GX_N and 0 <= gy < GY_N):
                            continue
                        wpt = _g2w(gx, gy)
                        for li, lname in ((0, "F.Cu"), (1, "B.Cu")):
                            if li == 1 and not allow_bcu:
                                continue
                            if (li, gx, gy) in seen_cells or not self.can_use(li, gx, gy, net):
                                continue
                            if _path_ok(r, lname, w_esc, [xy, wpt], net):
                                seen_cells.add((li, gx, gy))
                                found.append((li, gx, gy, [xy, wpt]))
                if len(found) >= 3:
                    return found
            return found

        starts = entry_nodes(a)
        goals = entry_nodes(b)
        if not starts or not goals:
            return None

        start_map = {(li, gx, gy): esc for li, gx, gy, esc in starts}
        goal_map = {(li, gx, gy): esc for li, gx, gy, esc in goals}
        gx_t = sum(g[1] for g in goals) / len(goals)
        gy_t = sum(g[2] for g in goals) / len(goals)

        pq = []
        dist = {}
        parent = {}
        for st in start_map:
            li, gx, gy = st
            h = math.hypot(gx - gx_t, gy - gy_t)
            c0 = 0.0 if li == 0 else 4.0
            dist[st] = c0
            parent[st] = None
            heapq.heappush(pq, (c0 + h, c0, st))

        DIRS = ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
                (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414))
        best_goal = None
        expansions = 0
        MAX_EXP = 7500

        while pq and expansions < MAX_EXP:
            _, gcost, cur = heapq.heappop(pq)
            if cur in goal_map:
                best_goal = cur
                break
            if gcost > dist.get(cur, 1e18):
                continue
            expansions += 1
            li, gx, gy = cur
            lmult = 1.0 if li == 0 else 4.0

            for dx, dy, step in DIRS:
                nx, ny = gx + dx, gy + dy
                if not (0 <= nx < GX_N and 0 <= ny < GY_N):
                    continue
                if not self.can_use(li, nx, ny, net):
                    continue
                if dx != 0 and dy != 0:
                    if not (self.can_use(li, gx + dx, gy, net) and self.can_use(li, gx, gy + dy, net)):
                        continue
                nxt = (li, nx, ny)
                nc = gcost + step * lmult
                if nc < dist.get(nxt, 1e18):
                    dist[nxt] = nc
                    parent[nxt] = cur
                    heapq.heappush(pq, (nc + math.hypot(nx - gx_t, ny - gy_t), nc, nxt))

            if allow_bcu:
                nli = 1 - li
                if self.can_use(nli, gx, gy, net):
                    wpt = _g2w(gx, gy)
                    if r.via_problem(wpt, net, via_size, via_drill) is None:
                        nxt = (nli, gx, gy)
                        nc = gcost + 16.0
                        if nc < dist.get(nxt, 1e18):
                            dist[nxt] = nc
                            parent[nxt] = cur
                            heapq.heappush(pq, (nc + math.hypot(gx - gx_t, gy - gy_t), nc, nxt))

        if best_goal is None:
            return None

        chain = []
        cur = best_goal
        while cur is not None:
            chain.append(cur)
            cur = parent[cur]
        chain.reverse()

        segs, vias = [], []
        esc_a = start_map[chain[0]]
        esc_b = goal_map[chain[-1]]
        s_layer = "F.Cu" if chain[0][0] == 0 else "B.Cu"
        if len(esc_a) >= 2 and math.dist(esc_a[0], esc_a[-1]) > 1e-4:
            segs.append((s_layer, w_esc, esc_a))

        run_li = chain[0][0]
        run_pts = [_g2w(chain[0][1], chain[0][2])]
        for st in chain[1:]:
            if st[0] != run_li:
                lname = "F.Cu" if run_li == 0 else "B.Cu"
                if len(run_pts) >= 2:
                    segs.append((lname, w, _simplify_grid_pts(run_pts)))
                vpt = _g2w(st[1], st[2])
                vias.append(vpt)
                run_li = st[0]
                run_pts = [vpt]
            else:
                run_pts.append(_g2w(st[1], st[2]))
        lname = "F.Cu" if run_li == 0 else "B.Cu"
        if len(run_pts) >= 2:
            segs.append((lname, w, _simplify_grid_pts(run_pts)))
        if len(esc_b) >= 2 and math.dist(esc_b[0], esc_b[-1]) > 1e-4:
            segs.append((lname, w_esc, list(reversed(esc_b))))

        for vpt in vias:
            if r.via_problem(vpt, net, via_size, via_drill) is not None:
                return None
        resolved = []
        for lname, sw, pts in segs:
            if _path_ok(r, lname, sw, pts, net):
                resolved.append((lname, sw, pts))
            elif sw > w_esc and _path_ok(r, lname, w_esc, pts, net):
                resolved.append((lname, w_esc, pts))
            else:
                return None

        for vpt in vias:
            r.via(vpt, net, via_size, via_drill)
        for lname, sw, pts in resolved:
            r.track(lname, sw, *pts, net=net)
        return True


def route_seg(r, gr, w, start_ref, end_ref, net=None, prefer_layer="F.Cu", allow_bcu=True, via_size=0.6, via_drill=0.3):
    a = r.P(*start_ref) if isinstance(start_ref[0], str) else start_ref
    b = r.P(*end_ref) if isinstance(end_ref[0], str) else end_ref
    if net is None:
        net = r.net(*start_ref) if isinstance(start_ref[0], str) else r.net(*end_ref)
    if math.dist(a, b) < 1e-4:
        return True

    for cand in _ortho_paths(a, b):
        if _path_ok(r, prefer_layer, w, cand, net):
            r.track(prefer_layer, w, *cand, net=net)
            return True

    if gr.find_path(a, b, net, w, via_size=via_size, via_drill=via_drill, allow_bcu=allow_bcu):
        return True

    if w > 0.20 and gr.find_path(a, b, net, 0.20, via_size=via_size, via_drill=via_drill, allow_bcu=allow_bcu):
        return True

    print(f"UNROUTED {net}: {start_ref} -> {end_ref}", flush=True)
    r.track("B.Cu" if allow_bcu else prefer_layer, w, a, b, net=net)
    return False


def connect_chain(r, gr, w, refs, net=None, prefer_layer="F.Cu", allow_bcu=True, via_size=0.6, via_drill=0.3):
    pts = [(ref, r.P(*ref) if isinstance(ref[0], str) else ref) for ref in refs]
    uniq, seen = [], set()
    for ref, xy in pts:
        key = (round(xy[0], 3), round(xy[1], 3))
        if key not in seen:
            seen.add(key)
            uniq.append((ref, xy))
    if len(uniq) < 2:
        return
    if net is None:
        for ref, _ in uniq:
            if isinstance(ref[0], str):
                net = r.net(*ref)
                break
    connected = [uniq[0]]
    remaining = uniq[1:]
    while remaining:
        best = None
        for idx, (rb, pb) in enumerate(remaining):
            for ra, pa in connected:
                d = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
                if best is None or d < best[0]:
                    best = (d, ra, rb, idx)
        _, ra, rb, idx = best
        route_seg(r, gr, w, ra, rb, net=net, prefer_layer=prefer_layer, allow_bcu=allow_bcu,
                  via_size=via_size, via_drill=via_drill)
        connected.append(remaining.pop(idx))


def build(r):
    gr = GridRouter(r)

    # =========================================================================
    # 0. RESERVE LOCAL SMD GND VIAS FIRST
    # =========================================================================
    r.via_near("U1", "40", prefer=(1, 0))
    r.via_near("U2", "15", prefer=(0, -1))
    r.via_near("U2", "16", prefer=(-1, 0))
    r.via_near("U2", "10", prefer=(1, 0))
    r.track("F.Cu", 0.30, ("U2", "21", 0), ("U2", "16"))
    for a_p, b_p in zip(range(5, 8), range(6, 9)):
        r.track("F.Cu", 0.30, ("U3", str(a_p)), ("U3", str(b_p)))
    for a_p, b_p in zip(range(9, 13), range(10, 14)):
        r.track("F.Cu", 0.30, ("U3", str(a_p)), ("U3", str(b_p)))
    r.via_near("U3", "7", prefer=(-1, 0))
    r.via_near("U3", "11", prefer=(1, 0))

    r.track("F.Cu", 0.35, ("U5", "1"), pt(8.8, 26.09))
    r.track("F.Cu", 0.35, ("U5", "3"), pt(8.8, 28.63))
    r.track("F.Cu", 0.35, pt(8.8, 26.09), pt(8.8, 28.63), net="GND")
    r.via(pt(8.8, 28.63), "GND", 0.6, 0.3)
    r.track("F.Cu", 0.45, ("U5", "9", 0), pt(12.8, 25.6))
    r.via(pt(12.8, 25.6), "GND", 0.6, 0.3)
    r.track("F.Cu", 0.45, ("U5", "9", 0), pt(12.8, 30.4))
    r.via(pt(12.8, 30.4), "GND", 0.6, 0.3)

    r.track("F.Cu", 0.40, ("J3", "A1"), ("J3", "SH", 0))
    r.track("F.Cu", 0.40, ("J3", "B1"), ("J3", "SH", 2))
    for sw in ("SW1", "SW2", "SW3"):
        r.track("F.Cu", 0.30, (sw, "2", 0), (sw, "2", 1))

    gnd_smd = [
        ("C1", "2"), ("C2", "2"), ("C3", "2"), ("C4", "2"), ("C5", "2"), ("C6", "2"), ("C7", "2"),
        ("C8", "2"), ("C9", "2"), ("C10", "2"), ("C11", "2"), ("C12", "2"), ("C13", "2"), ("C15", "2"),
        ("C16", "2"), ("C17", "2"), ("C18", "2"), ("C19", "2"), ("C20", "2"), ("C21", "2"), ("C22", "2"),
        ("C23", "2"), ("C24", "2"),
        ("D4", "2"), ("D9", "2"),
        ("LED1", "1"), ("LED2", "1"), ("LED3", "1"),
        ("Q2", "2"), ("Q3", "1"), ("Q4", "2"),
        ("R1", "2"), ("R3", "2"), ("R5", "2"), ("R10", "2"), ("R20", "2"), ("R21", "2"), ("R28", "2"), ("R29", "2"),
        ("SW1", "2", 0), ("SW2", "2", 0), ("SW3", "2", 0),
        ("TP4", "1"), ("U4", "2"), ("U6", "2"), ("U7", "2"), ("U8", "4"), ("U9", "2"),
    ]
    for item in gnd_smd:
        v = r.via_near(*item, max_r=2.5)
        if not v:
            route_seg(r, gr, 0.25, item, ("C8", "2"), net="GND")

    # =========================================================================
    # 1. ANALOG QUIET ZONE (U2 rot=90: 1..5 bottom -> R6, 6..10 right -> R34/R35/C14 -> U7 -> J4)
    # =========================================================================
    r.track("F.Cu", 0.25, ("U2", "1"), ("U2", "2"))
    r.track("F.Cu", 0.25, ("U2", "2"), pt(56.18, 18.0), ("R6", "1"))
    r.track("F.Cu", 0.25, ("U2", "3"), ("U2", "4"))
    r.track("F.Cu", 0.25, ("U2", "4"), pt(57.82, 18.0), ("R6", "2"))

    r.track("F.Cu", 0.25, ("U2", "5"), pt(58.3, 17.8), pt(64.8, 17.8), pt(64.8, 15.05), ("U7", "1"))
    r.track("F.Cu", 0.25, ("U2", "6"), pt(60.2, 15.8), pt(60.2, 17.8))
    r.track("F.Cu", 0.25, ("U7", "1"), pt(64.8, 15.05), pt(64.8, 19.8), pt(72.0, 19.8), ("J4", "1"))

    r.track("F.Cu", 0.25, ("U2", "7"), pt(60.6, 15.15), pt(60.6, 14.5), ("R34", "1"))
    r.track("F.Cu", 0.25, ("R34", "1"), pt(60.6, 17.0), ("C14", "1"))
    r.track("F.Cu", 0.25, ("R34", "2"), pt(64.2, 14.5), pt(64.2, 16.95), ("U7", "3"))
    r.track("F.Cu", 0.25, ("U7", "3"), pt(66.06, 18.8), pt(71.5, 18.8), pt(71.5, 17.0), ("J4", "2"))

    r.track("F.Cu", 0.25, ("U2", "8"), pt(60.2, 14.5), pt(60.2, 12.2), ("R35", "1"))
    r.track("F.Cu", 0.25, ("R35", "1"), pt(63.6, 13.3), pt(63.6, 17.0), ("C14", "2"))
    r.track("F.Cu", 0.25, ("U2", "9"), pt(59.8, 13.85), pt(59.8, 11.0), pt(63.03, 11.0), ("R35", "2"))
    r.track("F.Cu", 0.25, ("R35", "2"), pt(63.03, 11.0), pt(70.8, 11.0), pt(70.8, 13.5), ("J4", "3"))
    r.track("F.Cu", 0.25, ("U7", "4"), pt(70.8, 16.95), pt(70.8, 13.5))

    # RTD_AVDD cleanly along x=50.5 left of C16/C10 (leaving y=14..15 open for DRDY & +3V3)
    r.track("F.Cu", 0.30, ("FB1", "1"), ("C16", "1"), ("C10", "1"), pt(51.0, 15.8), ("U2", "20"))
    print("Block 0/1 Analog done", flush=True)

    # =========================================================================
    # 2. USB-C PAIR & PROTECTION
    # =========================================================================
    r.track("F.Cu", 0.20, ("J3", "B7"), pt(18.25, 50.1), pt(17.2, 49.5))
    r.track("F.Cu", 0.20, ("J3", "A7"), pt(19.25, 49.5))
    r.track("F.Cu", 0.20, ("J3", "A6"), pt(18.75, 50.3))
    r.track("F.Cu", 0.20, ("J3", "B6"), pt(19.75, 50.0), pt(22.5, 50.0))

    route_seg(r, gr, 0.25, pt(22.5, 50.0), ("U6", "3"), net=r.net("U6", "3"))
    route_seg(r, gr, 0.22, pt(18.75, 50.3), pt(22.5, 50.0), net=r.net("U6", "3"))
    route_seg(r, gr, 0.25, ("U6", "3"), ("R33", "1"))

    route_seg(r, gr, 0.22, pt(17.2, 49.5), pt(19.25, 49.5), net=r.net("U6", "1"))
    route_seg(r, gr, 0.25, pt(19.25, 49.5), ("U6", "1"), net=r.net("U6", "1"))
    route_seg(r, gr, 0.25, ("U6", "1"), ("R32", "1"))

    route_seg(r, gr, 0.25, ("R32", "2"), ("U1", "13"))
    route_seg(r, gr, 0.25, ("R33", "2"), ("U1", "14"))

    route_seg(r, gr, 0.25, ("J3", "A5"), ("R28", "1"))
    route_seg(r, gr, 0.25, ("J3", "B5"), ("R29", "1"))

    r.track("F.Cu", 0.30, ("J3", "A4"), pt(16.55, 50.5), pt(14.8, 50.5), ("D9", "1"))
    r.track("F.Cu", 0.30, ("J3", "A9"), pt(21.45, 50.4), ("D3", "2"))
    connect_chain(r, gr, 0.40, [("D9", "1"), ("C23", "1"), ("C24", "1"), ("D3", "2"), ("U6", "5"), ("D7", "2")],
                  net="/USB_VBUS", via_size=0.8, via_drill=0.4)
    print("Block 2 USB done", flush=True)

    # =========================================================================
    # 3. POWER BACKBONE
    # =========================================================================
    r.track("F.Cu", 0.80, ("J1", "1"), pt(9.0, 15.2), pt(9.0, 12.35), ("D4", "1"))
    r.track("F.Cu", 0.80, ("D4", "1"), pt(14.5, 12.35), ("Q3", "3"))

    r.track("F.Cu", 0.80, ("Q3", "2"), pt(15.26, 10.2), pt(20.8, 10.2), ("D1", "2"))
    connect_chain(r, gr, 0.45, [("Q3", "2"), ("D6", "2"), ("C17", "1"), ("U5", "4"), ("U5", "8"), ("R2", "1"), ("TP1", "1")],
                  net="/V_5V_IN", via_size=0.8, via_drill=0.4)

    r.track("F.Cu", 0.25, ("U5", "2"), ("R1", "1"))

    connect_chain(r, gr, 0.55, [("J2", "1"), ("C18", "1"), ("U5", "5"), ("Q1", "3"), ("TP2", "1"), ("R4", "1")],
                  net="/VBAT", via_size=0.8, via_drill=0.4)

    connect_chain(r, gr, 0.25, [("D6", "1"), ("D7", "1"), ("R10", "1"), ("Q1", "1")], net="Net-(D6-K)")

    r.track("F.Cu", 0.80, ("D1", "1"), ("Q1", "2"))
    r.track("F.Cu", 0.80, ("Q1", "2"), pt(20.8, 22.8), ("C22", "1"))
    r.track("F.Cu", 0.80, ("C22", "1"), ("C19", "1"), ("C15", "1"))
    r.track("F.Cu", 0.80, ("C22", "1"), pt(20.8, 29.45), ("U4", "1"), ("U4", "3"))
    connect_chain(r, gr, 0.45, [("C15", "1"), ("D3", "1"), ("D5", "1"), ("D8", "1"), ("J10", "1"), ("J13", "1"), ("J7", "1")],
                  net="/VSYS", via_size=0.8, via_drill=0.4)

    r.track("F.Cu", 0.60, ("U4", "5"), ("C20", "1"), ("C21", "1"))
    r.track("F.Cu", 0.60, ("C20", "1"), pt(29.2, 2.58), ("C8", "1"), ("U1", "2"))
    connect_chain(r, gr, 0.25, [
        ("C20", "1"), ("TP3", "1"), ("R7", "1"), ("D2", "1"), ("R16", "1"), ("R17", "1"),
        ("R24", "1"), ("R11", "1"), ("R12", "1"), ("R14", "1"), ("C13", "1"), ("R36", "1"), ("U8", "8"),
        ("C11", "1"), ("U3", "2"), ("R25", "1"), ("R26", "1"), ("R15", "1"), ("U9", "5"),
        ("R18", "1"), ("R19", "1"), ("R27", "1"), ("J11", "1"), ("J9", "1"), ("J5", "2"),
        ("C9", "1"), ("FB1", "2"), ("U2", "19"), ("R13", "1"), ("U7", "5"),
    ], net="+3V3", via_size=0.6, via_drill=0.3)
    print("Block 3 Power/+3V3 done", flush=True)

    # =========================================================================
    # 4. ANALOG DIVIDER SENSE & CONTROLS
    # =========================================================================
    connect_chain(r, gr, 0.25, [("R2", "2"), ("R3", "1"), ("C2", "1"), ("D2", "2"), ("TP5", "1"), ("U1", "5")], net="/MAINS_SENSE")
    connect_chain(r, gr, 0.25, [("R4", "2"), ("R5", "1"), ("C3", "1"), ("U1", "4")], net="/VBAT_ADC")
    r.track("F.Cu", 0.25, ("SW1", "1", 0), ("SW1", "1", 1))
    connect_chain(r, gr, 0.25, [("SW1", "1", 0), ("R7", "2"), ("C1", "1"), ("U1", "3")], net="/ESP_EN")
    r.track("F.Cu", 0.25, ("SW2", "1", 0), ("SW2", "1", 1))
    connect_chain(r, gr, 0.25, [("SW2", "1", 0), ("C7", "1"), ("U1", "27")], net="/ESP_BOOT")
    print("Block 4 Sense/Controls done", flush=True)

    # =========================================================================
    # 5. DIGITAL BUSES
    # =========================================================================
    connect_chain(r, gr, 0.22, [("U1", "20"), ("U8", "6"), ("U2", "12"), ("TP6", "1"), ("J9", "5")], net="/SPI_CLK")
    connect_chain(r, gr, 0.22, [("U1", "19"), ("U8", "5"), ("U2", "11"), ("J9", "3")], net="/SPI_MOSI")
    connect_chain(r, gr, 0.22, [("U1", "21"), ("U8", "2"), ("U2", "14"), ("J9", "4")], net="/SPI_MISO")
    connect_chain(r, gr, 0.22, [("U1", "22"), ("U8", "1"), ("R14", "2")], net="/FLASH_CS")
    connect_chain(r, gr, 0.22, [("U8", "3"), ("U8", "7"), ("R36", "2")], net=r.net("U8", "3"))
    connect_chain(r, gr, 0.22, [("U1", "18"), ("R13", "2"), ("U2", "13")], net="/RTD_CS")
    route_seg(r, gr, 0.22, ("U1", "17"), ("U2", "18"), net="/RTD_DRDY")
    connect_chain(r, gr, 0.22, [("U1", "31"), ("R18", "2"), ("J9", "6")], net="/RTD2_CS")
    route_seg(r, gr, 0.22, ("U1", "32"), ("J9", "7"), net="/RTD2_DRDY")

    connect_chain(r, gr, 0.25, [("U1", "12"), ("U3", "15"), ("R25", "2"), ("TP7", "1"), ("J5", "4")], net="/I2C_SDA")
    connect_chain(r, gr, 0.25, [("U1", "11"), ("U3", "16"), ("R26", "2"), ("J5", "3")], net="/I2C_SCL")
    connect_chain(r, gr, 0.25, [("U1", "7"), ("U3", "3"), ("R15", "2")], net="/RTC_INT")
    connect_chain(r, gr, 0.25, [("U3", "14"), ("C12", "1"), ("BT1", "1")], net="/CR2032_VBAT")

    route_seg(r, gr, 0.25, ("U1", "37"), ("TP8", "1"), net="/UART0_TX")
    route_seg(r, gr, 0.25, ("U1", "36"), ("TP9", "1"), net="/UART0_RX")
    route_seg(r, gr, 0.25, ("U1", "33"), ("J10", "3"), net="/UART1_TX")
    route_seg(r, gr, 0.25, ("U1", "34"), ("J10", "4"), net="/UART1_RX")
    print("Block 5 Buses done", flush=True)

    # =========================================================================
    # 6. EXTERNAL I/O, CHARGER STATUS, LEDs, BUZZER & HOOTER DRIVERS & U1 GND
    # =========================================================================
    route_seg(r, gr, 0.35, ("U1", "1"), ("C8", "2"), net="GND")
    route_seg(r, gr, 0.35, ("U1", "40"), ("U1", "41", 0), net="GND")

    connect_chain(r, gr, 0.25, [("U5", "7"), ("R16", "2"), ("U1", "39")], net="/CHG_STAT")
    connect_chain(r, gr, 0.25, [("U5", "6"), ("R17", "2"), ("U1", "38")], net="/CHG_STDBY")

    connect_chain(r, gr, 0.25, [("J6", "1"), ("U9", "1"), ("R11", "2"), ("R8", "1")], net="/DOOR_REED_EXT")
    connect_chain(r, gr, 0.25, [("R8", "2"), ("C4", "1"), ("U1", "6")], net="/DOOR_REED")

    r.track("F.Cu", 0.25, ("SW3", "1", 0), ("SW3", "1", 1))
    connect_chain(r, gr, 0.25, [("SW3", "1", 0), ("U9", "3"), ("R12", "2"), ("R9", "1"), ("J8", "1")], net="/MUTE_BTN_EXT")
    connect_chain(r, gr, 0.25, [("R9", "2"), ("C5", "1"), ("U1", "8")], net="/MUTE_BTN")

    connect_chain(r, gr, 0.25, [("U9", "4"), ("R19", "2"), ("C6", "1"), ("U1", "24"), ("J12", "1")], net="/TAMPER_SW")
    connect_chain(r, gr, 0.25, [("U9", "6"), ("R27", "2"), ("U1", "25"), ("J11", "2")], net="/ONEWIRE_IO")

    r.track("F.Cu", 0.25, ("R24", "2"), ("LED1", "2"))
    r.track("F.Cu", 0.25, ("R22", "2"), ("LED2", "2"))
    route_seg(r, gr, 0.25, ("U1", "10"), ("R22", "1"), net="/LED_NET")
    r.track("F.Cu", 0.25, ("R23", "2"), ("LED3", "2"))
    route_seg(r, gr, 0.25, ("U1", "23"), ("R23", "1"), net="/LED_ALARM")

    route_seg(r, gr, 0.25, ("U1", "9"), ("R30", "1"), net="/BUZZER_PWM")
    connect_chain(r, gr, 0.25, [("R30", "2"), ("R20", "1"), ("Q2", "1")], net="Net-(Q2-G)")
    connect_chain(r, gr, 0.40, [("Q2", "3"), ("D5", "2"), ("J7", "2")], net="Net-(D5-A)")

    route_seg(r, gr, 0.25, ("U1", "35"), ("R31", "1"), net="/HOOTER_PWM")
    connect_chain(r, gr, 0.25, [("R31", "2"), ("R21", "1"), ("Q4", "1")], net="Net-(Q4-G)")
    connect_chain(r, gr, 0.40, [("Q4", "3"), ("D8", "2"), ("J13", "2")], net="Net-(D8-A)")
    print("Block 6 IO done", flush=True)

    # =========================================================================
    # 7. SOLID B.Cu GND POUR + U1 RF KEEPOUT + TP4056 THERMAL POUR + STITCHING
    # =========================================================================
    ko_pts = [pt(28.0, -7.0), pt(52.0, -7.0), pt(52.0, 1.0), pt(28.0, 1.0)]
    r.keepout("B.Cu", ko_pts, name="ESP32_RF_KEEPOUT_BOT", forbid=("copperpour", "tracks", "vias"))
    r.keepout("F.Cu", ko_pts, name="ESP32_RF_KEEPOUT_TOP", forbid=("copperpour", "tracks", "vias"))

    r.rect("GND", "B.Cu", OX + 0.3, OY + 0.3, OX + 79.7, OY + 59.7, prio=0, solid=False, name="GND_BOT_PLANE",
           clearance=0.25, min_thick=0.2, thermal_gap=0.35, thermal_bridge=0.40)

    r.rect("GND", "F.Cu", OX + 9.0, OY + 22.0, OX + 17.5, OY + 34.0, prio=0, solid=True, name="GND_TP4056_THERM",
           clearance=0.25, min_thick=0.2, thermal_gap=0.30, thermal_bridge=0.40)

    r.via_field("GND", OX + 2.0, OY + 2.0, OX + 78.0, OY + 2.0, pitch=5.5)
    r.via_field("GND", OX + 2.0, OY + 58.0, OX + 78.0, OY + 58.0, pitch=5.5)
    r.via_field("GND", OX + 2.0, OY + 8.0, OX + 2.0, OY + 52.0, pitch=5.5)
    r.via_field("GND", OX + 78.0, OY + 8.0, OX + 78.0, OY + 52.0, pitch=5.5)
    r.via_field("GND", OX + 50.8, OY + 8.0, OX + 50.8, OY + 22.0, pitch=3.2)
    r.via_field("GND", OX + 8.0, OY + 8.0, OX + 72.0, OY + 52.0, pitch=7.5)
