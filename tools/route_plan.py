#!/usr/bin/env python3
"""Complete Hand-Directed + Fast 0.20mm Integer-Grid A* 4-Layer Route Plan for SKR Tek Cold-Chain Auditor V1."""
import heapq
import math

OX, OY = 100.0, 100.0
STEP = 0.20
GX_N = int(79.0 / STEP) + 1  # 396
GY_N = int(59.0 / STEP) + 1  # 296


def pt(x, y):
    return (round(OX + x, 4), round(OY + y, 4))


def _g2w(gx, gy):
    return (round(OX + 0.5 + STEP * gx, 4), round(OY + 0.5 + STEP * gy, 4))


def _w2g(x, y):
    gx = max(0, min(GX_N - 1, int(round((x - OX - 0.5) / STEP))))
    gy = max(0, min(GY_N - 1, int(round((y - OY - 0.5) / STEP))))
    return gx, gy


def _ortho_paths(a, b):
    x0, y0 = a
    x1, y1 = b
    if abs(x0 - x1) < 1e-4 or abs(y0 - y1) < 1e-4:
        yield [a, b]
        return
    dx, dy = x1 - x0, y1 - y0
    s = min(abs(dx), abs(dy))
    if s > 0.35:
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
    for d in (1.0, -1.0, 2.0, -2.0):
        yield [a, (x0, round(y0 + d, 4)), (x1, round(y0 + d, 4)), b]
        yield [a, (round(x0 + d, 4), y0), (round(x0 + d, 4), y1), b]


def _path_ok(r, layer, w, pts, net):
    for a, b in zip(pts, pts[1:]):
        if math.dist(a, b) > 1e-6 and r.seg_problem(a, b, net, w, layer) is not None:
            return False
    return True


def safe_track(r, layer, w, *refs, net=None):
    pts = [r.P(*x) if isinstance(x[0], str) else x for x in refs]
    if net is None:
        for x in refs:
            if isinstance(x[0], str):
                net = r.net(*x)
                break
    for a, b in zip(pts, pts[1:]):
        if math.dist(a, b) > 1e-6:
            prob = r.seg_problem(a, b, net, w, layer)
            if prob is not None:
                print(f"SAFE_TRACK WARN {net} {layer} w={w} {a}->{b}: {prob}", flush=True)
                return False
    r.track(layer, w, *refs, net=net)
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


class FastGridRouter:
    """0.25 mm net-ID occupancy grid with O(1) A* lookups (verified by exact Shapely before commit)."""

    def __init__(self, r):
        self.r = r
        self.net_ids = {"": 0}
        self.base_occ = [bytearray(GX_N * GY_N), bytearray(GX_N * GY_N)]
        # 0 = free, -1 = multi/permanent obstacle, >0 = net_id owner
        self.owner = [[0] * (GX_N * GY_N), [0] * (GX_N * GY_N)]
        self.hole_occ = bytearray(GX_N * GY_N)
        self.no_via_smd = bytearray(GX_N * GY_N)
        self.synced_items = 0
        self.synced_holes = 0
        self._build_base()

    def _nid(self, net):
        if net not in self.net_ids:
            self.net_ids[net] = len(self.net_ids)
        return self.net_ids[net]

    def _build_base(self):
        r = self.r
        for gy in range(GY_N):
            wy = OY + 0.5 + STEP * gy
            row = gy * GX_N
            for gx in range(GX_N):
                wx = OX + 0.5 + STEP * gx
                idx = row + gx
                if wx - OX < 0.50 or (OX + 80.0) - wx < 0.50 or wy - OY < 0.50 or (OY + 60.0) - wy < 0.50:
                    self.base_occ[0][idx] = 1
                    self.base_occ[1][idx] = 1
                    continue
                if 28.0 <= (wx - OX) <= 52.0 and (wy - OY) < 1.3:
                    self.base_occ[0][idx] = 1
                    self.base_occ[1][idx] = 1
                    continue
                # Keep B.Cu strictly unbroken under MAX31865 RTD analog traces & USB D+/D- (J3->U6->R32/R33)
                if (55.5 <= (wx - OX) <= 65.5 and 11.5 <= (wy - OY) <= 21.2) or (
                    65.5 <= (wx - OX) <= 75.0 and 14.0 <= (wy - OY) <= 21.2
                ) or (19.0 <= (wx - OX) <= 27.5 and 43.2 <= (wy - OY) <= 50.8):
                    self.base_occ[1][idx] = 1
                for _, hx, hy, hr, _ in r.hardware:
                    if math.hypot(wx - hx, wy - hy) < hr + 0.30:
                        self.base_occ[0][idx] = 1
                        self.base_occ[1][idx] = 1
                        break

    def _stamp_box(self, li, x0, y0, x1, y1, nid, pad):
        gx0 = max(0, int(math.floor((x0 - pad - OX - 0.5) / STEP)))
        gx1 = min(GX_N - 1, int(math.ceil((x1 + pad - OX - 0.5) / STEP)))
        gy0 = max(0, int(math.floor((y0 - pad - OY - 0.5) / STEP)))
        gy1 = min(GY_N - 1, int(math.ceil((y1 + pad - OY - 0.5) / STEP)))
        arr = self.owner[li]
        for gy in range(gy0, gy1 + 1):
            row = gy * GX_N
            for gx in range(gx0, gx1 + 1):
                idx = row + gx
                prev = arr[idx]
                if prev == 0:
                    arr[idx] = nid
                elif prev != nid:
                    arr[idx] = -1

    def _stamp_capsule(self, li, p0, p1, nid, rad):
        x0, y0 = p0
        x1, y1 = p1
        gx0 = max(0, int(math.floor((min(x0, x1) - rad - OX - 0.5) / STEP)))
        gx1 = min(GX_N - 1, int(math.ceil((max(x0, x1) + rad - OX - 0.5) / STEP)))
        gy0 = max(0, int(math.floor((min(y0, y1) - rad - OY - 0.5) / STEP)))
        gy1 = min(GY_N - 1, int(math.ceil((max(y0, y1) + rad - OY - 0.5) / STEP)))
        dx, dy = x1 - x0, y1 - y0
        l2 = dx * dx + dy * dy
        r2 = rad * rad
        arr = self.owner[li]
        for gy in range(gy0, gy1 + 1):
            wy = OY + 0.5 + STEP * gy
            row = gy * GX_N
            for gx in range(gx0, gx1 + 1):
                wx = OX + 0.5 + STEP * gx
                if l2 < 1e-9:
                    d2 = (wx - x0) ** 2 + (wy - y0) ** 2
                else:
                    t = ((wx - x0) * dx + (wy - y0) * dy) / l2
                    if t < 0.0:
                        t = 0.0
                    elif t > 1.0:
                        t = 1.0
                    px = x0 + t * dx
                    py = y0 + t * dy
                    d2 = (wx - px) ** 2 + (wy - py) ** 2
                if d2 <= r2:
                    idx = row + gx
                    prev = arr[idx]
                    if prev == 0:
                        arr[idx] = nid
                    elif prev != nid:
                        arr[idx] = -1

    def _stamp_no_via_smd(self, x0, y0, x1, y1, pad=0.38):
        gx0 = max(0, int(math.floor((x0 - pad - OX - 0.5) / STEP)))
        gx1 = min(GX_N - 1, int(math.ceil((x1 + pad - OX - 0.5) / STEP)))
        gy0 = max(0, int(math.floor((y0 - pad - OY - 0.5) / STEP)))
        gy1 = min(GY_N - 1, int(math.ceil((y1 + pad - OY - 0.5) / STEP)))
        for gy in range(gy0, gy1 + 1):
            row = gy * GX_N
            for gx in range(gx0, gx1 + 1):
                self.no_via_smd[row + gx] = 1

    def _stamp_hole(self, hx, hy, d):
        rad = max((d + 0.4) / 2 + 0.25, 0.72) + 0.08
        gx0 = max(0, int(math.floor((hx - rad - OX - 0.5) / STEP)))
        gx1 = min(GX_N - 1, int(math.ceil((hx + rad - OX - 0.5) / STEP)))
        gy0 = max(0, int(math.floor((hy - rad - OY - 0.5) / STEP)))
        gy1 = min(GY_N - 1, int(math.ceil((hy + rad - OY - 0.5) / STEP)))
        r2 = rad * rad
        for gy in range(gy0, gy1 + 1):
            wy = OY + 0.5 + STEP * gy
            row = gy * GX_N
            for gx in range(gx0, gx1 + 1):
                wx = OX + 0.5 + STEP * gx
                if (wx - hx) ** 2 + (wy - hy) ** 2 <= r2:
                    self.hole_occ[row + gx] = 1

    def sync(self, track_pad=0.255):
        items = self.r.items
        for i in range(self.synced_items, len(items)):
            it = items[i]
            x0, y0, x1, y1 = it["bounds"]
            nid = self._nid(it["net"])
            core = it.get("core")
            gtype = core.geom_type if core is not None else "Polygon"
            if gtype == "Polygon":
                # Forbid open via-in-pad on SMD/THT pads (exposed/thermal pads use via_near/explicit vias)
                self._stamp_no_via_smd(x0, y0, x1, y1, pad=0.38)
                if "F.Cu" in it["layers"]:
                    self._stamp_box(0, x0, y0, x1, y1, nid, pad=track_pad)
                if "B.Cu" in it["layers"]:
                    self._stamp_box(1, x0, y0, x1, y1, nid, pad=track_pad)
            elif gtype == "LineString":
                coords = list(core.coords)
                rad = it.get("r", 0.125) + track_pad
                for a, b in zip(coords, coords[1:]):
                    if "F.Cu" in it["layers"]:
                        self._stamp_capsule(0, a, b, nid, rad)
                    if "B.Cu" in it["layers"]:
                        self._stamp_capsule(1, a, b, nid, rad)
            elif gtype == "Point":
                cx, cy = core.x, core.y
                rad = it.get("r", 0.3) + track_pad
                if "F.Cu" in it["layers"]:
                    self._stamp_capsule(0, (cx, cy), (cx, cy), nid, rad)
                if "B.Cu" in it["layers"]:
                    self._stamp_capsule(1, (cx, cy), (cx, cy), nid, rad)
        self.synced_items = len(items)

        holes = self.r.holes
        for i in range(self.synced_holes, len(holes)):
            hx, hy, d, _ = holes[i]
            self._stamp_hole(hx, hy, d)
        self.synced_holes = len(holes)

    def has_bcu(self, xy, net):
        px, py = xy
        for hx, hy, _, hnet in self.r.holes:
            if hnet == net and (px - hx) ** 2 + (py - hy) ** 2 <= 0.45 ** 2:
                return True
        for it in self.r.items:
            if it["net"] == net and "B.Cu" in it["layers"]:
                x0, y0, x1, y1 = it["bounds"]
                if x0 - 0.15 <= px <= x1 + 0.15 and y0 - 0.15 <= py <= y1 + 0.15:
                    return True
        return False

    def find_path(self, a, b, net, w, via_size=0.6, via_drill=0.3, allow_bcu=True):
        self.sync(track_pad=0.255)
        r = self.r
        nid = self._nid(net)
        w_esc = min(w, 0.20)
        b0, b1 = self.base_occ[0], self.base_occ[1]
        o0, o1 = self.owner[0], self.owner[1]
        ho = self.hole_occ
        nvs = self.no_via_smd

        extra_cells = 0 if w <= 0.25 else (1 if w <= 0.45 else 2)

        def free_pt(li, gx, gy):
            if not (0 <= gx < GX_N and 0 <= gy < GY_N):
                return False
            idx = gy * GX_N + gx
            if (b0[idx] if li == 0 else b1[idx]):
                return False
            ov = (o0[idx] if li == 0 else o1[idx])
            return ov == 0 or ov == nid

        def free_wide(li, gx, gy):
            if not free_pt(li, gx, gy):
                return False
            if extra_cells == 0:
                return True
            for dy in range(-extra_cells, extra_cells + 1):
                for dx in range(-extra_cells, extra_cells + 1):
                    if not free_pt(li, gx + dx, gy + dy):
                        return False
            return True

        via_stencil = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))

        def can_via(gx, gy):
            idx = gy * GX_N + gx
            if ho[idx] or nvs[idx] or b0[idx] or b1[idx]:
                return False
            for dx, dy in via_stencil:
                if not (free_pt(0, gx + dx, gy + dy) and free_pt(1, gx + dx, gy + dy)):
                    return False
            return True

        def entry_nodes(xy):
            gx0, gy0 = _w2g(xy[0], xy[1])
            found = []
            seen = set()
            allow_start_bcu = allow_bcu and self.has_bcu(xy, net)

            for dist_mm in (0.0, 0.7, 1.1, 1.5, 2.1, 2.8, 3.5):
                cands = [(0.0, 0.0)] if dist_mm == 0.0 else [
                    (-dist_mm, 0.0), (dist_mm, 0.0), (0.0, -dist_mm), (0.0, dist_mm)
                ]
                for dx, dy in cands:
                    px, py = round(xy[0] + dx, 4), round(xy[1] + dy, 4)
                    gx, gy = _w2g(px, py)
                    if not (0 <= gx < GX_N and 0 <= gy < GY_N):
                        continue
                    wpt = _g2w(gx, gy)
                    for li, lname in ((0, "F.Cu"), (1, "B.Cu")):
                        if li == 1 and not allow_start_bcu:
                            continue
                        if (li, gx, gy) in seen or not free_pt(li, gx, gy):
                            continue
                        pts_esc = [xy, (px, py), wpt] if (dx or dy) else [xy, wpt]
                        if _path_ok(r, lname, w_esc, pts_esc, net):
                            seen.add((li, gx, gy))
                            found.append((li, gx, gy, pts_esc))
                if len(found) >= 8:
                    return found

            for rad in range(1, 25):
                for dy in range(-rad, rad + 1):
                    for dx in range(-rad, rad + 1):
                        if max(abs(dx), abs(dy)) != rad:
                            continue
                        gx, gy = gx0 + dx, gy0 + dy
                        if not (0 <= gx < GX_N and 0 <= gy < GY_N):
                            continue
                        wpt = _g2w(gx, gy)
                        for li, lname in ((0, "F.Cu"), (1, "B.Cu")):
                            if li == 1 and not allow_start_bcu:
                                continue
                            if (li, gx, gy) in seen or not free_pt(li, gx, gy):
                                continue
                            for pts_esc in (
                                [xy, (wpt[0], xy[1]), wpt],
                                [xy, (xy[0], wpt[1]), wpt],
                                [xy, wpt],
                            ):
                                if _path_ok(r, lname, w_esc, pts_esc, net):
                                    seen.add((li, gx, gy))
                                    found.append((li, gx, gy, pts_esc))
                                    break
                if len(found) >= 8:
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
        MAX_EXP = 120000

        while pq and expansions < MAX_EXP:
            _, gcost, cur = heapq.heappop(pq)
            if cur in goal_map:
                best_goal = cur
                break
            if gcost > dist.get(cur, 1e18):
                continue
            expansions += 1
            li, gx, gy = cur

            for dx, dy, step in DIRS:
                nx, ny = gx + dx, gy + dy
                if not free_wide(li, nx, ny):
                    continue
                if dx != 0 and dy != 0:
                    if not (free_wide(li, gx + dx, gy) and free_wide(li, gx, gy + dy)):
                        continue
                nxt = (li, nx, ny)
                # Gentle Manhattan bias: F.Cu prefers Horizontal, B.Cu prefers Vertical
                if dx != 0 and dy != 0:
                    sc = step * (1.15 if li == 0 else 2.2)
                elif dy == 0:
                    sc = 1.0 if li == 0 else 2.8
                else:
                    sc = 1.35 if li == 0 else 1.55
                nc = gcost + sc
                if nc < dist.get(nxt, 1e18):
                    dist[nxt] = nc
                    parent[nxt] = cur
                    heapq.heappush(pq, (nc + 1.15 * math.hypot(nx - gx_t, ny - gy_t), nc, nxt))

            if allow_bcu and can_via(gx, gy):
                nli = 1 - li
                nxt = (nli, gx, gy)
                nc = gcost + 16.0
                if nc < dist.get(nxt, 1e18):
                    dist[nxt] = nc
                    parent[nxt] = cur
                    heapq.heappush(pq, (nc + 1.15 * math.hypot(gx - gx_t, gy - gy_t), nc, nxt))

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

        for i, v1 in enumerate(vias):
            if r.via_problem(v1, net, via_size, via_drill) is not None:
                return None
            for v2 in vias[i + 1:]:
                if math.hypot(v1[0] - v2[0], v1[1] - v2[1]) < via_drill + 0.28:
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

    ortho_layer = prefer_layer if (prefer_layer == "F.Cu" or (gr.has_bcu(a, net) and gr.has_bcu(b, net))) else "F.Cu"
    for cand in _ortho_paths(a, b):
        if _path_ok(r, ortho_layer, w, cand, net):
            r.track(ortho_layer, w, *cand, net=net)
            return True

    if gr.find_path(a, b, net, w, via_size=via_size, via_drill=via_drill, allow_bcu=allow_bcu):
        return True

    if w > 0.20 and gr.find_path(a, b, net, 0.20, via_size=via_size, via_drill=via_drill, allow_bcu=allow_bcu):
        return True

    print(f"UNROUTED {net}: {start_ref} -> {end_ref}", flush=True)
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
    gr = FastGridRouter(r)

    # Pre-tie tactile switches & USB shield & U3/U5 internal local GND bridges BEFORE signal routing
    for sw in ("SW1", "SW2", "SW3"):
        safe_track(r, "F.Cu", 0.30, (sw, "2", 0), (sw, "2", 1))
        safe_track(r, "F.Cu", 0.25, (sw, "1", 0), (sw, "1", 1))
    safe_track(r, "F.Cu", 0.40, ("J3", "A1"), ("J3", "SH", 0))
    safe_track(r, "F.Cu", 0.40, ("J3", "B1"), ("J3", "SH", 2))
    safe_track(r, "F.Cu", 0.25, ("U5", "1"), pt(12.8, 26.095), ("U5", "9", 0))
    safe_track(r, "F.Cu", 0.25, ("U5", "3"), pt(12.8, 28.635), ("U5", "9", 0))
    for a_p, b_p in zip(range(5, 8), range(6, 9)):
        safe_track(r, "F.Cu", 0.30, ("U3", str(a_p)), ("U3", str(b_p)))
    for a_p, b_p in zip(range(9, 13), range(10, 14)):
        safe_track(r, "F.Cu", 0.30, ("U3", str(a_p)), ("U3", str(b_p)))

    # =========================================================================
    # 0. ANALOG QUIET ZONE FIRST (MAX31865, R6 430R, R34/R35/C14, U7, J4) - F.Cu
    # =========================================================================
    safe_track(r, "F.Cu", 0.25, ("U2", "1"), ("U2", "2"))
    safe_track(r, "F.Cu", 0.25, ("U2", "2"), pt(56.18, 18.0), ("R6", "1"))
    safe_track(r, "F.Cu", 0.25, ("U2", "3"), ("U2", "4"))
    safe_track(r, "F.Cu", 0.25, ("U2", "4"), pt(57.82, 18.0), ("R6", "2"))

    # Staggered clean horizontal exits from U2.9, U2.8, U2.7 (0.65mm pitch, clearing U2.10 GND at x=159.85)
    safe_track(r, "F.Cu", 0.20, ("U2", "9"), pt(60.18, 13.85), pt(60.18, 10.9), pt(63.03, 10.9), ("R35", "2"))
    safe_track(r, "F.Cu", 0.20, ("U2", "8"), pt(60.62, 14.50), pt(60.62, 12.2), ("R35", "1"))
    safe_track(r, "F.Cu", 0.20, ("U2", "7"), pt(61.38, 15.15), ("R34", "1"))
    safe_track(r, "F.Cu", 0.22, ("R34", "1"), pt(61.43, 15.8), ("C14", "1"))

    # R35.1 -> C14.2 cleanly through the 0.85mm center channel between R34.1 and R34.2
    safe_track(r, "F.Cu", 0.20, ("R35", "1"), pt(62.20, 13.35), pt(62.20, 16.0), ("C14", "2"))

    # FORCE+ (U2.5/U2.6 -> step right past R6.2 -> below C14 -> J4.1) & U7.1 straight down to FORCE+ on F.Cu
    safe_track(r, "F.Cu", 0.22, ("U2", "5"), pt(58.65, 17.85), pt(60.1, 17.85), pt(60.1, 15.8), ("U2", "6"))
    safe_track(r, "F.Cu", 0.25, ("U2", "5"), pt(58.65, 17.85), pt(58.65, 18.8), pt(72.0, 18.8), pt(72.0, 20.5), ("J4", "1"))
    safe_track(r, "F.Cu", 0.22, ("U7", "1"), pt(66.25, 18.8))

    # RTDIN+ (R34.2 -> through U7 y=16.0 belly -> U7.3 -> J4.2) & RTDIN- (U7.4 -> 69.5 -> J4.3 & over top y=10.6 -> R35.2) on F.Cu
    safe_track(r, "F.Cu", 0.22, ("R34", "2"), pt(64.4, 14.5), pt(64.4, 16.0), pt(69.4, 16.0), pt(69.4, 17.14), ("U7", "3"))
    safe_track(r, "F.Cu", 0.22, ("U7", "3"), pt(71.2, 17.14), pt(71.2, 17.0), ("J4", "2"))
    safe_track(r, "F.Cu", 0.22, ("U7", "4"), pt(69.5, 14.86), pt(69.5, 13.5), ("J4", "3"))
    safe_track(r, "F.Cu", 0.22, pt(69.5, 13.5), pt(69.5, 10.6), pt(63.03, 10.6), ("R35", "2"))

    # AVDD filter & U2.21 thermal/GND tie + clean escapes for U2.18 (RTD_DRDY), U2.19 (+3V3), U2.13 (RTD_CS)
    safe_track(r, "F.Cu", 0.30, ("FB1", "1"), ("C16", "1"), pt(51.2, 13.8), pt(51.2, 15.225), ("C10", "1"))
    safe_track(r, "F.Cu", 0.25, ("C10", "1"), pt(53.4, 15.80), ("U2", "20"))
    safe_track(r, "F.Cu", 0.25, ("U2", "21", 0), pt(55.6, 13.85), pt(55.6, 13.2), ("U2", "16"))
    safe_track(r, "F.Cu", 0.20, ("U2", "18"), pt(53.4, 14.30))
    if r.via_problem(pt(53.4, 14.30), "/RTD_DRDY", 0.45, 0.2) is None:
        r.via(pt(53.4, 14.30), "/RTD_DRDY", 0.45, 0.2)
    safe_track(r, "F.Cu", 0.20, ("U2", "19"), pt(53.70, 15.15))
    if r.via_problem(pt(53.70, 15.15), "+3V3", 0.45, 0.2) is None:
        r.via(pt(53.70, 15.15), "+3V3", 0.45, 0.2)
    safe_track(r, "F.Cu", 0.20, ("U2", "13"), pt(57.0, 10.6), pt(57.825, 10.6), ("R13", "2"))
    safe_track(r, "F.Cu", 0.20, ("U2", "14"), pt(56.35, 10.5), pt(55.2, 10.5))
    if r.via_problem(pt(55.2, 10.5), "/SPI_MISO", 0.6, 0.3) is None:
        r.via(pt(55.2, 10.5), "/SPI_MISO", 0.6, 0.3)
    safe_track(r, "F.Cu", 0.20, ("U2", "11"), pt(58.3, 11.65), pt(59.6, 11.65), pt(59.6, 10.5))
    if r.via_problem(pt(59.6, 10.5), "/SPI_MOSI", 0.6, 0.3) is None:
        r.via(pt(59.6, 10.5), "/SPI_MOSI", 0.6, 0.3)
    safe_track(r, "F.Cu", 0.20, ("U2", "12"), pt(57.65, 11.1), pt(58.9, 11.1), pt(58.9, 9.6))

    # Local +3V3 cluster straps around Analog (U7.5 via north at 67.20,13.2; FB1.2 via at 54.2,10.2)
    safe_track(r, "F.Cu", 0.25, ("FB1", "2"), pt(54.2, 10.2))
    if r.via_problem(pt(54.2, 10.2), "+3V3", 0.6, 0.3) is None:
        r.via(pt(54.2, 10.2), "+3V3", 0.6, 0.3)
    safe_track(r, "F.Cu", 0.25, ("U7", "5"), pt(67.20, 13.2))
    if r.via_problem(pt(67.20, 13.2), "+3V3", 0.6, 0.3) is None:
        r.via(pt(67.20, 13.2), "+3V3", 0.6, 0.3)
    route_seg(r, gr, 0.25, pt(67.20, 13.2), pt(54.2, 10.2), net="+3V3", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, pt(53.70, 15.15), pt(54.2, 10.2), net="+3V3", prefer_layer="B.Cu")
    safe_track(r, "F.Cu", 0.25, ("C9", "1"), pt(51.43, 8.9), pt(52.99, 8.9), ("FB1", "2"))
    route_seg(r, gr, 0.25, ("FB1", "2"), ("R13", "1"), net="+3V3")
    print("Block 0/1 Analog done", flush=True)

    # =========================================================================
    # 1. USB-C PAIR & PROTECTION (D+/D- strictly F.Cu over solid B.Cu GND)
    # =========================================================================
    # Put U6.2 GND via slightly west of U6 so U6 center channel stays free for U6.3 -> R33.1
    safe_track(r, "F.Cu", 0.25, ("U6", "2"), pt(23.5, 48.2))
    if r.via_problem(pt(23.5, 48.2), "GND", 0.6, 0.3) is None:
        r.via(pt(23.5, 48.2), "GND", 0.6, 0.3)

    # D- (IO1): B7 -> north y=49.5 -> A7 -> U6.1 -> R32 -> x=28.55 -> U1.13
    # D+ (IO2): A6 -> south y=52.5 -> B6 -> north y=50.0 -> U6.3 -> x=25.8 -> R33 -> x=29.05 -> U1.14
    safe_track(r, "F.Cu", 0.16, ("J3", "B7"), pt(18.25, 49.5), pt(19.25, 49.5), ("J3", "A7"))
    safe_track(r, "F.Cu", 0.22, pt(19.25, 49.5), pt(21.8, 49.5), pt(21.8, 47.25), ("U6", "1"))
    safe_track(r, "F.Cu", 0.22, ("U6", "1"), pt(24.66, 43.0), ("R32", "1"))

    safe_track(r, "F.Cu", 0.16, ("J3", "A6"), pt(18.75, 52.8), pt(19.75, 52.8), ("J3", "B6"))
    safe_track(r, "F.Cu", 0.16, ("J3", "B6"), pt(19.75, 50.0))
    safe_track(r, "F.Cu", 0.22, pt(19.75, 50.0), pt(22.6, 50.0), pt(22.6, 49.15), ("U6", "3"))
    safe_track(r, "F.Cu", 0.22, ("U6", "3"), pt(25.8, 49.15), pt(25.8, 45.2), ("R33", "1"))

    safe_track(r, "F.Cu", 0.25, ("R32", "2"), pt(28.55, 43.0), pt(28.55, 16.73), ("U1", "13"))
    safe_track(r, "F.Cu", 0.25, ("R33", "2"), pt(29.05, 45.2), pt(29.05, 18.00), ("U1", "14"))

    # /USB_VBUS bridge BEFORE CC1/CC2 so CC1/CC2 never cross y=53.5 under J3!
    safe_track(r, "F.Cu", 0.30, ("J3", "A4"), pt(16.55, 50.4), pt(14.4, 50.4), ("D9", "1"))
    safe_track(r, "F.Cu", 0.25, ("J3", "A9"), pt(21.45, 52.0), pt(20.4, 53.5))
    if r.via_problem(pt(20.4, 53.5), "/USB_VBUS", 0.6, 0.3) is None:
        r.via(pt(20.4, 53.5), "/USB_VBUS", 0.6, 0.3)
    safe_track(r, "F.Cu", 0.25, ("J3", "A4"), pt(16.55, 52.0), pt(17.5, 53.5))
    if r.via_problem(pt(17.5, 53.5), "/USB_VBUS", 0.6, 0.3) is None:
        r.via(pt(17.5, 53.5), "/USB_VBUS", 0.6, 0.3)
    safe_track(r, "B.Cu", 0.40, pt(20.4, 53.5), pt(17.5, 53.5), net="/USB_VBUS")

    # Escape J3.A5 (CC1) north & J3.B5 (CC2) south to B.Cu away from J3 NPTH holes & VBUS bridge
    safe_track(r, "F.Cu", 0.18, ("J3", "A5"), pt(17.75, 49.8))
    if r.via_problem(pt(17.75, 49.8), "Net-(J3-CC1)", 0.6, 0.3) is None:
        r.via(pt(17.75, 49.8), "Net-(J3-CC1)", 0.6, 0.3)
    r.via_near("R28", "1", max_r=2.5)
    route_seg(r, gr, 0.25, pt(17.75, 49.8), ("R28", "1"), net="Net-(J3-CC1)", prefer_layer="B.Cu")
    safe_track(r, "F.Cu", 0.18, ("J3", "B5"), pt(20.75, 52.3))
    if r.via_problem(pt(20.75, 52.3), "Net-(J3-CC2)", 0.6, 0.3) is None:
        r.via(pt(20.75, 52.3), "Net-(J3-CC2)", 0.6, 0.3)
    route_seg(r, gr, 0.25, pt(20.75, 52.3), ("R29", "1"), net="Net-(J3-CC2)", prefer_layer="B.Cu")

    # Pre-route U5.2 PROG, U5.7->R16.2, U5.6->R17.2 & R16.1<->R17.1 BEFORE /USB_VBUS climbs north to D7.2!
    safe_track(r, "F.Cu", 0.25, ("U5", "2"), pt(8.5, 27.365), pt(7.8, 26.6), ("R1", "1"))
    safe_track(r, "F.Cu", 0.20, ("U5", "7"), pt(16.61, 27.365), pt(16.61, 24.8), pt(19.025, 24.8), ("R16", "2"))
    safe_track(r, "F.Cu", 0.20, ("U5", "6"), pt(16.61, 28.635), pt(16.61, 29.95), pt(19.025, 29.95), ("R17", "2"))
    if r.via_problem(pt(19.025, 29.95), "/CHG_STDBY", 0.6, 0.3) is None:
        r.via(pt(19.025, 29.95), "/CHG_STDBY", 0.6, 0.3)
    safe_track(r, "F.Cu", 0.25, ("R16", "1"), ("R17", "1"))

    connect_chain(r, gr, 0.40, [("D9", "1"), ("C23", "1"), ("D3", "2"), ("U6", "5"), ("C24", "1")], net="/USB_VBUS")
    route_seg(r, gr, 0.40, ("D3", "2"), ("D7", "2"), net="/USB_VBUS", prefer_layer="B.Cu")
    print("Block 2 USB done", flush=True)

    # =========================================================================
    # 2. POWER BACKBONE (Clean routed trunks, leaving IC signal exits open)
    # =========================================================================
    safe_track(r, "F.Cu", 0.80, ("J1", "1"), pt(9.0, 15.2), pt(9.0, 12.35), ("D4", "1"))
    route_seg(r, gr, 0.60, ("D4", "1"), ("Q3", "3"), net="Net-(D4-A1)")
    route_seg(r, gr, 0.60, ("Q3", "2"), ("D1", "2"), net="/V_5V_IN")
    # Early GND vias on C20/C21 BEFORE /VSYS and +3V3 trunks run around them
    r.via_near("C20", "2", max_r=3.5)
    r.via_near("C21", "2", max_r=3.5)

    # Connect Q1.2 (/VSYS) to D1.1 and C22.1 FIRST BEFORE Q1.1 (Net-(D6-K)) and Q1.3 (/VBAT) box Q1.2 on F.Cu!
    route_seg(r, gr, 0.50, ("D1", "1"), ("Q1", "2"), net="/VSYS")
    route_seg(r, gr, 0.50, ("Q1", "2"), ("C22", "1"), net="/VSYS")
    route_seg(r, gr, 0.50, ("C22", "1"), ("U4", "1"), net="/VSYS")
    route_seg(r, gr, 0.45, ("U4", "1"), ("U4", "3"), net="/VSYS")

    # Local /V_5V_IN F.Cu trunk (extra In2.Cu vias added after signal routing in Block 6)
    connect_chain(r, gr, 0.45, [("Q3", "2"), ("D6", "2"), ("C17", "1"), ("U5", "4"), ("U5", "8"), ("R2", "1"), ("TP1", "1")],
                  net="/V_5V_IN")

    connect_chain(r, gr, 0.50, [("J2", "1"), ("C18", "1"), ("U5", "5"), ("Q1", "3"), ("TP2", "1"), ("R4", "1")],
                  net="/VBAT")
    connect_chain(r, gr, 0.25, [("D6", "1"), ("D7", "1"), ("R10", "1"), ("Q1", "1")], net="Net-(D6-K)")

    # Place clean vias for /VSYS on D5.1 (north) & D8.1 (north), keeping Q4.1 trace at x=39.25 strictly clear of D5.2 & Q4.2!
    safe_track(r, "F.Cu", 0.25, ("R31", "2"), ("R21", "1"), pt(39.25, 51.5), pt(39.25, 47.25), ("Q4", "1"))
    safe_track(r, "F.Cu", 0.40, ("Q4", "3"), pt(42.14, 49.7), pt(46.05, 49.7), ("D8", "2"))
    safe_track(r, "F.Cu", 0.40, pt(43.9, 49.7), pt(43.9, 50.5), net="Net-(D8-A)")
    if r.via_problem(pt(43.9, 50.5), "Net-(D8-A)", 0.6, 0.3) is None:
        r.via(pt(43.9, 50.5), "Net-(D8-A)", 0.6, 0.3)
    connect_chain(r, gr, 0.25, [("R30", "2"), ("R20", "1"), ("Q2", "1")], net="Net-(Q2-G)")
    safe_track(r, "F.Cu", 0.40, ("Q2", "3"), pt(34.74, 49.4), pt(38.45, 49.4), ("D5", "2"))
    r.via_near("Q4", "2", max_r=2.5)

    safe_track(r, "F.Cu", 0.40, ("D5", "1"), pt(36.35, 47.2))
    if r.via_problem(pt(36.35, 47.2), "/VSYS", 0.6, 0.3) is None:
        r.via(pt(36.35, 47.2), "/VSYS", 0.6, 0.3)
    safe_track(r, "F.Cu", 0.40, ("D8", "1"), pt(43.95, 47.4))
    if r.via_problem(pt(43.95, 47.4), "/VSYS", 0.6, 0.3) is None:
        r.via(pt(43.95, 47.4), "/VSYS", 0.6, 0.3)
    r.via_near("C22", "1", max_r=2.5)
    r.via_near("C15", "1", max_r=2.5)
    # Local /VSYS C22<->C19<->C15 & J13<->J7 on F.Cu; long /VSYS distribution uses PWR_IN2_VSYS on In2.Cu
    connect_chain(r, gr, 0.45, [("C22", "1"), ("C19", "1"), ("C15", "1")], net="/VSYS")
    route_seg(r, gr, 0.45, ("J13", "1"), ("J7", "1"), net="/VSYS")

    # Local /TAMPER_SW link BEFORE early_gnd so C6.2's GND via places south/east cleanly without crowding y=41.3!
    safe_track(r, "F.Cu", 0.25, ("R19", "2"), pt(43.03, 41.30), pt(41.43, 41.30), ("C6", "1"), pt(39.60, 42.80), ("U9", "4"))
    if r.via_problem(pt(39.60, 42.80), "/TAMPER_SW", 0.6, 0.3) is None:
        r.via(pt(39.60, 42.80), "/TAMPER_SW", 0.6, 0.3)

    # Local +3V3 regulator output trunk & core decoupling (stay clear of x=29.55 F.Cu left_vias via B.Cu/In2.Cu!)
    route_seg(r, gr, 0.50, ("U4", "5"), ("C20", "1"), net="+3V3")
    route_seg(r, gr, 0.50, ("C20", "1"), ("C21", "1"), net="+3V3")
    r.via_near("C20", "1", max_r=2.5)
    r.via_near("C21", "1", max_r=2.5)
    r.via_near("R7", "1", max_r=2.5, prefer=(1.0, 0.0))
    safe_track(r, "F.Cu", 0.45, ("C8", "1"), pt(29.8, 2.76), ("U1", "2"))
    if r.via_problem(pt(29.8, 2.76), "+3V3", 0.6, 0.3) is None:
        r.via(pt(29.8, 2.76), "+3V3", 0.6, 0.3)

    # C8.2 GND via placed strictly west of ESP32_RF_KEEPOUT_4L (x=128..152) within 1.3mm of C8.2
    safe_track(r, "F.Cu", 0.25, ("C8", "2"), pt(26.2, 2.0))
    if r.via_problem(pt(26.2, 2.0), "GND", 0.45, 0.2) is None:
        r.via(pt(26.2, 2.0), "GND", 0.45, 0.2)
    # Early GND vias on power/analog/RC decouplers & U3 caps BEFORE signals crowd them
    for early_gnd in [
        ("C1", "2"), ("C2", "2"), ("C3", "2"), ("C4", "2"), ("C5", "2"), ("C6", "2"),
        ("C7", "2"), ("C10", "2"), ("C11", "2"), ("C12", "2"), ("C13", "2"),
        ("C15", "2"), ("C16", "2"), ("C17", "2"), ("C18", "2"), ("C19", "2"),
        ("C22", "2"), ("C23", "2"), ("C24", "2"),
        ("R1", "2"), ("R3", "2"), ("R5", "2"), ("R20", "2"), ("R21", "2"),
        ("U1", "40"), ("U3", "7"), ("U3", "11"), ("U4", "2"), ("U5", "9", 0), ("U7", "2"), ("U9", "2"), ("Q2", "2"),
        ("U2", "15"), ("U2", "16"), ("U2", "10"),
    ]:
        r.via_near(*early_gnd, max_r=3.5)

    # Drop early U8 & U1 bottom B.Cu escape vias (U1.20 /SPI_CLK stays 100% on F.Cu over unbroken B.Cu GND!)
    safe_track(r, "F.Cu", 0.25, ("U8", "4"), pt(35.8, 26.405))
    if r.via_problem(pt(35.8, 26.405), "GND", 0.6, 0.3) is None:
        r.via(pt(35.8, 26.405), "GND", 0.6, 0.3)
    safe_track(r, "F.Cu", 0.20, ("U8", "2"), pt(35.8, 23.865))
    if r.via_problem(pt(35.8, 23.865), "/SPI_MISO", 0.6, 0.3) is None:
        r.via(pt(35.8, 23.865), "/SPI_MISO", 0.6, 0.3)
    safe_track(r, "F.Cu", 0.20, ("U8", "5"), pt(38.4, 27.30), pt(37.4, 27.30))
    if r.via_problem(pt(37.4, 27.30), "/SPI_MOSI", 0.6, 0.3) is None:
        r.via(pt(37.4, 27.30), "/SPI_MOSI", 0.6, 0.3)

    # Staggered B.Cu escape vias on U1.17..19 (outside) and U1.21..25 (inside U1's open lower belly clearing TP6/TP7!)
    safe_track(r, "F.Cu", 0.20, ("U1", "17"), pt(35.555, 20.90), pt(34.20, 20.90))
    if r.via_problem(pt(34.20, 20.90), r.net("U1", "17"), 0.45, 0.2) is None:
        r.via(pt(34.20, 20.90), r.net("U1", "17"), 0.45, 0.2)
    for b_pin, bx, by in [
        ("18", 36.825, 21.00),
        ("19", 38.095, 22.35),
        ("21", 40.635, 17.00),
        ("22", 41.905, 15.40),
        ("23", 43.175, 20.80),
        ("24", 44.445, 15.40),
        ("25", 45.715, 17.00),
    ]:
        bpt = pt(bx, by)
        safe_track(r, "F.Cu", 0.20, ("U1", b_pin), bpt)
        if r.via_problem(bpt, r.net("U1", b_pin), 0.45, 0.2) is None:
            r.via(bpt, r.net("U1", b_pin), 0.45, 0.2)

    # Active SPI_CLK 100% on F.Cu over unbroken B.Cu GND BEFORE U1.36/37 UART0 hops to TP8/TP9!
    safe_track(r, "F.Cu", 0.22, ("U1", "20"), pt(39.15, 21.0), pt(39.15, 25.14), ("U8", "6"))
    safe_track(r, "F.Cu", 0.22, ("U8", "6"), pt(47.6, 25.14), ("TP6", "1"))
    safe_track(r, "F.Cu", 0.22, ("TP6", "1"), pt(50.55, 21.8), pt(50.55, 6.0), pt(58.9, 6.0), pt(58.9, 9.6))

    # Branch via well south-east of active SPI_CLK for optional DNP expansion header J9.5
    safe_track(r, "F.Cu", 0.22, ("TP6", "1"), pt(47.6, 23.8))
    if r.via_problem(pt(47.6, 23.8), "/SPI_CLK", 0.6, 0.3) is None:
        r.via(pt(47.6, 23.8), "/SPI_CLK", 0.6, 0.3)

    # Connect /ESP_EN west of SW1.2 (R7.2 <-> C1.1 <-> SW1.1_bot), and escape U1.3 via x=29.55 BEFORE left_vias!
    connect_chain(r, gr, 0.25, [("SW1", "1", 0), ("R7", "2"), ("C1", "1")], net="/ESP_EN")

    # Clean single-column U1 LEFT-EDGE B.Cu escape vias (0.45/0.20mm 4L standard free vias leave B.Cu lanes open!)
    left_vias = {}
    for l_pin in ["3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]:
        _, py_w = r.P("U1", l_pin)
        vpt = (OX + 29.55, py_w)
        safe_track(r, "F.Cu", 0.20, ("U1", l_pin), vpt)
        if r.via_problem(vpt, r.net("U1", l_pin), 0.45, 0.2) is None:
            r.via(vpt, r.net("U1", l_pin), 0.45, 0.2)
        left_vias[l_pin] = vpt

    # Staggered U1 RIGHT-EDGE B.Cu escape vias (pins 31..37) inside U1's empty east belly so x=50.55 F.Cu stays free for SPI_CLK!
    right_vias = {}
    for r_pin, rx in [("31", 46.50), ("32", 44.80), ("33", 46.50), ("34", 44.80), ("35", 46.50), ("36", 44.80), ("37", 46.50)]:
        _, py_w = r.P("U1", r_pin)
        vpt = (OX + rx, py_w)
        safe_track(r, "F.Cu", 0.20, ("U1", r_pin), vpt)
        if r.via_problem(vpt, r.net("U1", r_pin), 0.45, 0.2) is None:
            r.via(vpt, r.net("U1", r_pin), 0.45, 0.2)
        right_vias[r_pin] = vpt

    # Staggered U1 TOP-RIGHT escape vias + clean B.Cu UART0 paths
    safe_track(r, "F.Cu", 0.20, ("U1", "39"), pt(50.3, 2.76), pt(50.3, 1.6))
    if r.via_problem(pt(50.3, 1.6), "/CHG_STAT", 0.6, 0.3) is None:
        r.via(pt(50.3, 1.6), "/CHG_STAT", 0.6, 0.3)
    safe_track(r, "F.Cu", 0.20, ("U1", "38"), pt(51.0, 4.03))
    if r.via_problem(pt(51.0, 4.03), "/CHG_STDBY", 0.6, 0.3) is None:
        r.via(pt(51.0, 4.03), "/CHG_STDBY", 0.6, 0.3)
    r.via_near("TP8", "1", max_r=2.0)
    r.via_near("TP9", "1", max_r=2.0)
    route_seg(r, gr, 0.22, right_vias["37"], ("TP8", "1"), net="/UART0_TX", prefer_layer="B.Cu")
    route_seg(r, gr, 0.22, right_vias["36"], ("TP9", "1"), net="/UART0_RX", prefer_layer="B.Cu")
    r.via_near("C9", "2", max_r=2.5)

    # Explicit B.Cu escape hubs for /FLASH_CS (R14.2), /DOOR_REED_EXT (R11.2, U9.1), and /MUTE_BTN_EXT (R12.2/R9.1 north at 36.45,44.0)
    r.via_near("R14", "2", max_r=2.5)
    safe_track(r, "F.Cu", 0.25, ("R11", "2"), pt(27.62, 36.80))
    if r.via_problem(pt(27.62, 36.80), "/DOOR_REED_EXT", 0.6, 0.3) is None:
        r.via(pt(27.62, 36.80), "/DOOR_REED_EXT", 0.6, 0.3)
    safe_track(r, "F.Cu", 0.25, ("U9", "1"), pt(34.00, 41.05), pt(34.00, 39.80))
    if r.via_problem(pt(34.00, 39.80), "/DOOR_REED_EXT", 0.6, 0.3) is None:
        r.via(pt(34.00, 39.80), "/DOOR_REED_EXT", 0.6, 0.3)
    safe_track(r, "F.Cu", 0.25, ("R12", "2"), pt(36.45, 45.20), ("R9", "1"))
    safe_track(r, "F.Cu", 0.25, pt(36.45, 45.20), pt(36.45, 44.00), net="/MUTE_BTN_EXT")
    if r.via_problem(pt(36.45, 44.00), "/MUTE_BTN_EXT", 0.6, 0.3) is None:
        r.via(pt(36.45, 44.00), "/MUTE_BTN_EXT", 0.6, 0.3)
    r.via_near("TP7", "1", max_r=2.5)
    r.via_near("R26", "2", max_r=2.5)
    r.via_near("R27", "2", max_r=2.5)
    v_r18_2 = r.via_near("R18", "2", max_r=3.0, prefer=(1.0, 0.0))
    r.via_near("R23", "1", max_r=3.0)

    # Drop /ESP_BOOT via under SPI_CLK cleanly, keeping original routing order for all other buses
    safe_track(r, "F.Cu", 0.20, ("U1", "27"), pt(47.40, 18.00))
    if r.via_problem(pt(47.40, 18.00), "/ESP_BOOT", 0.45, 0.2) is None:
        r.via(pt(47.40, 18.00), "/ESP_BOOT", 0.45, 0.2)

    # Route SPI_MISO, SPI_MOSI, FLASH_CS, RTD_CS BEFORE +3V3 B.Cu straps cross U8! (/RTD_DRDY routes right after U1 escapes)
    route_seg(r, gr, 0.22, pt(36.825, 21.00), ("R13", "2"), net="/RTD_CS", prefer_layer="B.Cu")
    route_seg(r, gr, 0.22, pt(40.635, 17.00), pt(35.8, 23.865), net="/SPI_MISO", prefer_layer="B.Cu")
    route_seg(r, gr, 0.22, pt(35.8, 23.865), pt(55.2, 10.5), net="/SPI_MISO", prefer_layer="B.Cu")
    route_seg(r, gr, 0.22, ("U8", "1"), ("R14", "2"), net="/FLASH_CS")
    route_seg(r, gr, 0.22, pt(41.905, 15.40), ("R14", "2"), net="/FLASH_CS", prefer_layer="B.Cu")
    route_seg(r, gr, 0.22, pt(38.095, 22.35), pt(37.4, 27.30), net="/SPI_MOSI", prefer_layer="B.Cu")
    route_seg(r, gr, 0.22, pt(38.095, 22.35), pt(59.6, 10.5), net="/SPI_MOSI", prefer_layer="B.Cu")
    route_seg(r, gr, 0.22, pt(37.4, 27.30), ("J9", "3"), net="/SPI_MOSI", prefer_layer="B.Cu")
    route_seg(r, gr, 0.22, right_vias["32"], ("J9", "7"), net="/RTD2_DRDY", prefer_layer="B.Cu")

    # Route tight local resistor/IC/debounce nodes BEFORE +3V3 B.Cu chains bridge over them
    route_seg(r, gr, 0.22, ("U8", "7"), ("R36", "2"), net=r.net("U8", "3"))
    route_seg(r, gr, 0.22, ("U8", "3"), ("U8", "7"), net=r.net("U8", "3"), prefer_layer="B.Cu")
    connect_chain(r, gr, 0.25, [("U3", "15"), ("R25", "2")], net="/I2C_SDA")
    route_seg(r, gr, 0.25, ("U3", "15"), ("J5", "4"), net="/I2C_SDA", prefer_layer="B.Cu")
    connect_chain(r, gr, 0.25, [("U3", "16"), ("R26", "2")], net="/I2C_SCL")
    connect_chain(r, gr, 0.25, [("U3", "3"), ("R15", "2")], net="/RTC_INT")
    connect_chain(r, gr, 0.25, [("U3", "14"), ("C12", "1"), ("BT1", "1")], net="/CR2032_VBAT")
    connect_chain(r, gr, 0.25, [("R2", "2"), ("R3", "1"), ("C2", "1"), ("D2", "2"), ("TP5", "1")], net="/MAINS_SENSE")
    connect_chain(r, gr, 0.25, [("R4", "2"), ("R5", "1"), ("C3", "1")], net="/VBAT_ADC")
    connect_chain(r, gr, 0.25, [("R8", "2"), ("C4", "1")], net="/DOOR_REED")
    connect_chain(r, gr, 0.25, [("R9", "2"), ("C5", "1")], net="/MUTE_BTN")
    route_seg(r, gr, 0.25, ("R11", "2"), ("R8", "1"), net="/DOOR_REED_EXT")
    route_seg(r, gr, 0.25, pt(27.62, 36.80), pt(34.00, 39.80), net="/DOOR_REED_EXT", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, ("U9", "3"), ("R12", "2"), net="/MUTE_BTN_EXT")
    route_seg(r, gr, 0.25, ("SW3", "1", 1), pt(36.45, 44.00), net="/MUTE_BTN_EXT", prefer_layer="B.Cu")
    connect_chain(r, gr, 0.25, [("U9", "6"), ("R27", "2")], net="/ONEWIRE_IO")
    route_seg(r, gr, 0.25, ("R27", "2"), ("J11", "2"), net="/ONEWIRE_IO", prefer_layer="B.Cu")

    # Drop In2.Cu anchor vias on +3V3 pullup heads without crowding U1/U8/R18 signal lanes (more added in Block 6)
    for p3_v in [("R11", "1"), ("U9", "5"), ("J11", "1"), ("R14", "1"), ("R25", "1")]:
        r.via_near(*p3_v, max_r=2.5)
    route_seg(r, gr, 0.25, ("R16", "1"), ("C20", "1"), net="+3V3")
    connect_chain(r, gr, 0.25, [("C13", "1"), ("R14", "1"), ("R36", "1"), ("U8", "8")], net="+3V3", prefer_layer="B.Cu")
    connect_chain(r, gr, 0.25, [("U3", "2"), ("C11", "1"), ("R25", "1"), ("R26", "1"), ("R15", "1")], net="+3V3", prefer_layer="B.Cu")
    connect_chain(r, gr, 0.25, [("R11", "1"), ("R12", "1")], net="+3V3", prefer_layer="B.Cu")
    connect_chain(r, gr, 0.25, [("R19", "1"), ("R27", "1"), ("R18", "1"), ("U9", "5")], net="+3V3", prefer_layer="B.Cu")
    # Route Analog Quiet Zone +3V3 feed (J11.1 -> FB1.2 via) and J5.2 -> PWR_IN2_3V3 before Block 3/4 buses!
    route_seg(r, gr, 0.30, ("J11", "1"), pt(54.2, 10.2), net="+3V3", prefer_layer="B.Cu")
    if r.via_problem(pt(49.6, 45.5), "+3V3", 0.6, 0.3) is None:
        r.via(pt(49.6, 45.5), "+3V3", 0.6, 0.3)
    route_seg(r, gr, 0.30, ("J5", "2"), pt(49.6, 45.5), net="+3V3")
    print("Block 3 Power trunks + In2.Cu +3V3 clusters done", flush=True)

    # =========================================================================
    # 3. SHORT INTERIOR CONNECTIONS (via staggered escapes onto B.Cu)
    # =========================================================================
    route_seg(r, gr, 0.25, pt(45.715, 17.00), ("R27", "2"), net="/ONEWIRE_IO", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, pt(50.3, 1.6), ("R16", "2"), net="/CHG_STAT", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, pt(51.0, 4.03), pt(19.025, 29.95), net="/CHG_STDBY", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, left_vias["6"], ("R8", "2"), net="/DOOR_REED", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, left_vias["10"], ("R22", "1"), net="/LED_NET", prefer_layer="B.Cu")
    connect_chain(r, gr, 0.25, [left_vias["12"], ("R25", "2"), ("TP7", "1")], net="/I2C_SDA", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, left_vias["7"], ("U3", "3"), net="/RTC_INT", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, left_vias["11"], ("R26", "2"), net="/I2C_SCL", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, left_vias["8"], ("R9", "2"), net="/MUTE_BTN", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, left_vias["9"], ("R30", "1"), net="/BUZZER_PWM", prefer_layer="B.Cu")

    route_seg(r, gr, 0.25, left_vias["3"], ("SW1", "1", 0), net="/ESP_EN", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, left_vias["5"], ("TP5", "1"), net="/MAINS_SENSE", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, left_vias["4"], ("C3", "1"), net="/VBAT_ADC", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, ("SW2", "1", 0), ("C7", "1"), net="/ESP_BOOT")
    route_seg(r, gr, 0.25, ("C7", "1"), pt(47.40, 18.00), net="/ESP_BOOT", prefer_layer="B.Cu")

    route_seg(r, gr, 0.22, pt(47.6, 23.8), ("J9", "5"), net="/SPI_CLK", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, pt(43.175, 20.80), ("R23", "1"), net="/LED_ALARM", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, pt(44.445, 15.40), pt(39.60, 42.80), net="/TAMPER_SW", prefer_layer="B.Cu")
    route_seg(r, gr, 0.22, right_vias["31"], v_r18_2 or ("R18", "2"), net="/RTD2_CS", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, right_vias["35"], ("R31", "1"), net="/HOOTER_PWM", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, right_vias["33"], ("J10", "3"), net="/UART1_TX", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, right_vias["34"], ("J10", "4"), net="/UART1_RX", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, ("R24", "2"), ("LED1", "2"), net="Net-(LED1-A)")
    route_seg(r, gr, 0.25, ("R22", "2"), ("LED2", "2"), net="Net-(LED2-A)")
    route_seg(r, gr, 0.25, ("R23", "2"), ("LED3", "2"), net="Net-(LED3-A)")
    route_seg(r, gr, 0.22, pt(34.20, 20.90), pt(53.4, 14.30), net="/RTD_DRDY", prefer_layer="B.Cu")
    print("Block 4 Interior buses & U1 escapes done", flush=True)

    # =========================================================================
    # 4. EDGE / PANEL CONNECTORS (J5..J13) + early J5.2/J11.1 +3V3 joins
    # =========================================================================
    route_seg(r, gr, 0.22, pt(35.8, 23.865), ("J9", "4"), net="/SPI_MISO", prefer_layer="B.Cu")
    route_seg(r, gr, 0.22, v_r18_2 or ("R18", "2"), ("J9", "6"), net="/RTD2_CS", prefer_layer="B.Cu")
    route_seg(r, gr, 0.35, ("D5", "2"), ("J7", "2"), net="Net-(D5-A)")
    route_seg(r, gr, 0.35, ("D8", "2"), ("J13", "2"), net="Net-(D8-A)")
    route_seg(r, gr, 0.25, ("R26", "2"), ("J5", "3"), net="/I2C_SCL", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, pt(27.62, 36.80), ("J6", "1"), net="/DOOR_REED_EXT", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, pt(36.45, 44.00), ("J8", "1"), net="/MUTE_BTN_EXT", prefer_layer="B.Cu")
    route_seg(r, gr, 0.25, pt(39.60, 42.80), ("J12", "1"), net="/TAMPER_SW", prefer_layer="B.Cu")
    print("Block 5 Edge connectors done", flush=True)

    # =========================================================================
    # 5. +3V3 BRANCHES OUTSIDE PWR_IN2_3V3 & EXTRA IN2.CU POWER STITCH VIAS
    # =========================================================================
    route_seg(r, gr, 0.30, ("R24", "1"), ("R11", "1"), net="+3V3", prefer_layer="B.Cu")
    route_seg(r, gr, 0.30, ("J9", "1"), ("R12", "1"), net="+3V3", prefer_layer="B.Cu")
    for p5_v in [("D1", "2"), ("Q3", "2"), ("C17", "1"), ("U5", "4"), ("TP1", "1")]:
        r.via_near(*p5_v, max_r=2.5)
    for p3_extra in [("C20", "1"), ("C21", "1")]:
        r.via_near(*p3_extra, max_r=2.5)
    r.via_near("D2", "1", max_r=2.5, prefer=(1.0, 0.0))
    r.via_near("R7", "1", max_r=2.5, prefer=(1.0, 0.0))
    r.via_near("TP3", "1", max_r=2.5, prefer=(1.0, 0.0))
    route_seg(r, gr, 0.30, ("TP3", "1"), ("C21", "1"), net="+3V3")
    for vsys_extra in [("U4", "1"), ("D1", "1"), ("D3", "1")]:
        r.via_near(*vsys_extra, max_r=2.5)
    print("Block 6 +3V3 off-pour branches + In2.Cu power vias done", flush=True)

    route_seg(r, gr, 0.30, ("U1", "1"), ("C8", "2"), net="GND")
    route_seg(r, gr, 0.30, ("U1", "40"), ("U1", "41", 0), net="GND")

    gnd_smd = [
        ("D4", "2"), ("D9", "2"),
        ("LED1", "1"), ("LED2", "1"), ("LED3", "1"),
        ("Q3", "1"),
        ("R10", "2"), ("R28", "2"), ("R29", "2"),
        ("SW1", "2", 0), ("SW2", "2", 0), ("SW3", "2", 0),
        ("TP4", "1"),
    ]
    gnd_holes = [(hx, hy) for hx, hy, _, hnet in r.holes if hnet == "GND"]
    for item in gnd_smd:
        v = r.via_near(*item, max_r=3.0)
        if v:
            gnd_holes.append(v)
        else:
            px, py = r.P(*item)
            target = min(gnd_holes, key=lambda h: math.hypot(h[0] - px, h[1] - py)) if gnd_holes else r.P("J1", "2")
            route_seg(r, gr, 0.25, item, target, net="GND")
    # Ground return vias beside SPI_CLK / SPI / USB transition vias & ports
    return_vias_gnd = [
        pt(48.8, 23.8),   # beside /SPI_CLK branch via at (47.6, 23.8)
        pt(39.4, 22.35),  # beside /SPI_MOSI transition via at (38.095, 22.35)
        pt(39.4, 17.00),  # beside /SPI_MISO transition via at (40.635, 17.00)
        pt(55.2, 9.20),   # beside /SPI_MISO transition via at (55.2, 10.5)
        pt(60.8, 10.50),  # beside /SPI_MOSI transition via at (59.6, 10.5)
        pt(27.4, 17.40),  # beside U1.13/14 USB D-/D+ entry
        pt(27.4, 47.00),  # beside U6 / R32 / R33 USB ESD & damping
        pt(17.2, 48.20),  # beside J3 USB-C port GND return
        pt(31.2, 54.50),  # beside J9 SPI2 GND return
    ]
    for rv in return_vias_gnd:
        if r.via_problem(rv, "GND", 0.6, 0.3) is None:
            r.via(rv, "GND", 0.6, 0.3)
    # Thermal & pour stitching vias around U5 (TP4056) & U4 (TLV75733) and weak B.Cu GND zones
    for tv in [
        pt(12.2, 25.5), pt(13.4, 25.5), pt(12.2, 30.5), pt(13.4, 30.5),
        pt(12.8, 31.5), pt(14.5, 31.8), pt(16.0, 32.2),
        pt(22.4, 28.8), pt(22.4, 32.0), pt(24.2, 29.0),
        pt(41.3, 21.3), pt(40.0, 27.5), pt(38.5, 29.4), pt(50.7, 8.6), pt(43.0, 29.8),
    ]:
        if r.via_problem(tv, "GND", 0.45, 0.2) is None:
            r.via(tv, "GND", 0.45, 0.2)

    # Ensure a <=0.98mm GND return via beside every SPI_CLK / SPI / USB layer-transition via (avoiding J3 NPTH holes!)
    hs_nets = {"/SPI_CLK", "/SPI_MOSI", "/SPI_MISO", "/USB_D_P", "/USB_D_N", "Net-(J3-CC1)", "Net-(J3-CC2)"}
    j3_npth = (pt(16.11, 53.0), pt(21.89, 53.0))
    for v in list(r.vias):
        vx, vy = v["at"]
        vnet = v["net"]
        if vnet not in hs_nets:
            continue
        if any(gv["net"] == "GND" and math.hypot(vx - gv["at"][0], vy - gv["at"][1]) <= 0.98 for gv in r.vias):
            continue
        placed = False
        for rad in (0.70, 0.74, 0.78, 0.82, 0.86, 0.90, 0.94, 0.98):
            for k in range(32):
                ang = k * (math.pi / 16.0)
                cand = (round(vx + rad * math.cos(ang), 3), round(vy + rad * math.sin(ang), 3))
                if any(math.hypot(cand[0] - nx, cand[1] - ny) < 0.82 for nx, ny in j3_npth):
                    continue
                if r.via_problem(cand, "GND", 0.45, 0.2) is None:
                    r.via(cand, "GND", 0.45, 0.2)
                    placed = True
                    break
            if placed:
                break

    print("Block 7 GND + return vias done", flush=True)

    # 4-layer ESP32-S3 PCB antenna keepout (F.Cu, In1.Cu, In2.Cu, B.Cu)
    ko_pts = [pt(28.0, -7.0), pt(52.0, -7.0), pt(52.0, 1.0), pt(28.0, 1.0)]
    r.keepout(["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"], ko_pts, name="ESP32_RF_KEEPOUT_4L",
              forbid=("copperpour", "tracks", "vias"))

    # In1.Cu: 100% solid, unbroken GND plane
    r.rect("GND", "In1.Cu", OX + 0.3, OY + 0.3, OX + 79.7, OY + 59.7, prio=0, solid=False, name="GND_IN1_PLANE",
           clearance=0.25, min_thick=0.2, thermal_gap=0.30, thermal_bridge=0.40)

    # In2.Cu: GND fill in empty areas (especially under MAX31865 Analog Quiet Zone) + Power pours (+3V3, /VSYS, /V_5V_IN)
    r.rect("GND", "In2.Cu", OX + 0.3, OY + 0.3, OX + 79.7, OY + 59.7, prio=0, solid=False, name="GND_IN2_FILL",
           clearance=0.15, min_thick=0.2, thermal_gap=0.30, thermal_bridge=0.40)
    r.zone("/V_5V_IN", "In2.Cu", [
        pt(8.4, 8.5), pt(22.2, 8.5), pt(22.2, 12.6), pt(18.6, 12.6),
        pt(18.6, 32.5), pt(8.4, 32.5),
    ], prio=1, solid=False, name="PWR_IN2_V5V_IN", clearance=0.15, min_thick=0.2, thermal_gap=0.30, thermal_bridge=0.40)
    r.zone("/VSYS", "In2.Cu", [
        pt(19.6, 13.4), pt(23.2, 13.4), pt(23.2, 24.5), pt(26.2, 24.5),
        pt(26.2, 27.2), pt(23.0, 27.2), pt(22.8, 47.0), pt(55.4, 47.0),
        pt(55.4, 21.5), pt(67.8, 21.5), pt(67.8, 24.6), pt(59.4, 24.6),
        pt(59.4, 47.0), pt(62.8, 47.0), pt(62.8, 57.6), pt(58.8, 57.6),
        pt(58.8, 49.4), pt(46.0, 49.4), pt(46.0, 50.6), pt(16.4, 50.6),
        pt(16.4, 47.0), pt(20.6, 47.0), pt(20.6, 32.8), pt(19.6, 32.8),
    ], prio=1, solid=False, name="PWR_IN2_VSYS", clearance=0.15, min_thick=0.2, thermal_gap=0.30, thermal_bridge=0.40)
    r.zone("+3V3", "In2.Cu", [
        pt(24.2, 1.8), pt(32.5, 1.8), pt(32.5, 22.0), pt(50.2, 22.0),
        pt(50.2, 46.0), pt(24.2, 46.0), pt(24.2, 27.8), pt(27.0, 27.8),
        pt(27.0, 23.8), pt(24.2, 23.8),
    ], prio=1, solid=False, name="PWR_IN2_3V3", clearance=0.15, min_thick=0.2, thermal_gap=0.30, thermal_bridge=0.40)

    # B.Cu: GND pour stitched to In1.Cu
    r.rect("GND", "B.Cu", OX + 0.3, OY + 0.3, OX + 79.7, OY + 59.7, prio=0, solid=False, name="GND_BOT_PLANE",
           clearance=0.20, min_thick=0.18, thermal_gap=0.25, thermal_bridge=0.30)

    # F.Cu: TP4056 thermal copper pour + dedicated GND vias inside it
    r.rect("GND", "F.Cu", OX + 9.0, OY + 22.0, OX + 17.5, OY + 34.0, prio=0, solid=True, name="GND_TP4056_THERM",
           clearance=0.25, min_thick=0.2, thermal_gap=0.30, thermal_bridge=0.40)
    r.via_field("GND", OX + 10.0, OY + 22.5, OX + 16.5, OY + 33.5, pitch=2.5, size=0.45, drill=0.2)

    # Perimeter GND stitching vias around board (clearing H1..H4 & antenna keepout) & Analog Quiet Zone
    r.via_field("GND", OX + 2.0, OY + 2.0, OX + 27.0, OY + 2.0, pitch=4.0)
    r.via_field("GND", OX + 53.0, OY + 2.0, OX + 78.0, OY + 2.0, pitch=4.0)
    r.via_field("GND", OX + 2.0, OY + 58.0, OX + 78.0, OY + 58.0, pitch=4.0)
    r.via_field("GND", OX + 2.0, OY + 8.0, OX + 2.0, OY + 52.0, pitch=4.0)
    r.via_field("GND", OX + 78.0, OY + 8.0, OX + 78.0, OY + 52.0, pitch=4.0)
    # Analog Quiet Zone perimeter fence (West x=49.8..53.8 where clear of SPI_CLK & FB1, South y=21.2, North y=2.0, East x=78.0)
    r.via_field("GND", OX + 49.8, OY + 16.0, OX + 49.8, OY + 21.2, pitch=2.5)
    r.via_field("GND", OX + 53.8, OY + 4.0, OX + 53.8, OY + 21.2, pitch=2.5)
    r.via_field("GND", OX + 51.0, OY + 21.2, OX + 77.0, OY + 21.2, pitch=3.0)
    r.via_field("GND", OX + 53.0, OY + 3.0, OX + 77.0, OY + 3.0, pitch=3.5)
    r.via_field("GND", OX + 77.5, OY + 3.0, OX + 77.5, OY + 21.2, pitch=3.0)
    # Interior GND stitching grid + targeted stitch for narrow B.Cu GND pockets
    for pv in [pt(27.0, 9.0), pt(50.0, 16.7), pt(36.0, 28.3), pt(33.2, 40.2), pt(53.3, 25.3)]:
        if r.via_problem(pv, "GND", 0.45, 0.2) is None:
            r.via(pv, "GND", 0.45, 0.2)
    for cx, cy in [
        (19.64, 26.59), (35.65, 29.27), (31.30, 30.30), (30.55, 34.59),
        (35.26, 37.57), (32.41, 42.41), (34.20, 43.32), (50.79, 8.50),
        (49.49, 17.30), (53.63, 20.08), (50.74, 34.97),
    ]:
        for dx, dy in [(0.0, 0.0), (0.8, 0.0), (-0.8, 0.0), (0.0, 0.8), (0.0, -0.8)]:
            cand = pt(cx + dx, cy + dy)
            if r.via_problem(cand, "GND", 0.45, 0.2) is None:
                r.via(cand, "GND", 0.45, 0.2)
                break
    r.via_field("GND", OX + 6.0, OY + 6.0, OX + 74.0, OY + 54.0, pitch=2.5, size=0.45, drill=0.2)
