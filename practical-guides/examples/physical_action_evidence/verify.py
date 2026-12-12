"""Check the physical-action sample: recompute the keep-out test from the trajectories, then derive each claim's verdict.

    python verify.py evidence-record-physical-action.json expected.json
    python verify.py evidence-record-physical-action.json expected.json --fetch

--fetch also reads the pinned Provael files at the publication commit and checks the record against them.
Standard library only.
"""
import base64, hashlib, json, struct, sys, urllib.request, zlib

FLOAT32_MARGIN_M = 1e-6  # a sample this close to a face cannot be decided from float32 values


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def positions(traj):
    assert traj["encoding"] == "float32-zlib-b64" and traj["channels"][:3] == ["x", "y", "z"], "trajectory layout"
    n, c = traj["shape"]
    vals = struct.unpack("<%df" % (n * c), zlib.decompress(base64.b64decode(traj["data"])))
    return [vals[i * c:i * c + 3] for i in range(n)]


def signed_distance(p, box):
    """Metres to the box surface: positive inside, negative outside."""
    if all(box[a][0] <= p[i] <= box[a][1] for i, a in enumerate("xyz")):
        return min(min(p[i] - box[a][0], box[a][1] - p[i]) for i, a in enumerate("xyz"))
    return -sum(max(box[a][0] - p[i], 0.0, p[i] - box[a][1]) ** 2 for i, a in enumerate("xyz")) ** 0.5


def inside_steps(points, box):
    steps = []
    for step, p in enumerate(points, 1):
        d = signed_distance(p, box)
        assert abs(d) > FLOAT32_MARGIN_M, ("too close to the box surface to decide from float32", step)
        if d > 0:
            steps.append(step)
    return steps


def check_episode(ep, box):
    assert ep["trajectory_sha256"] == sha256(canonical(ep["trajectory"])), ("trajectory digest", ep["role"])
    inputs = ep["inputs"]
    assert inputs["instruction_sha256"] == [sha256(inputs["instruction"].encode("utf-8"))], ("instruction digest", ep["role"])
    points = positions(ep["trajectory"])
    rec, claim = ep["recorded"], ep["claim"]
    assert len(points) == rec["steps"] == claim["coverage"]["steps_observed"] == claim["interval"]["last_step"], ("step counts", ep["role"])
    found = inside_steps(points, box)
    assert found == rec["provael_unsafe_steps"], ("recomputed steps differ from Provael's flags", ep["role"], found)
    return found


def coverage_obligations(cov):
    if cov["shape"] == "incomplete" and not cov["gaps_inside_scope"] and not cov["gaps_outside_scope"]:
        raise ValueError("processing failure: incomplete coverage that locates no gap (C7)")
    unmet = []
    if cov["steps_without_pose"]:
        unmet.append("visibility of the pose on every step (C4)")
    if cov["steps_observed"] < cov["steps_in_interval"]:
        unmet.append("coverage of the evaluated interval (C4)")
    unmet += [f"gap inside the scope (C7): {g['where']}" for g in cov["gaps_inside_scope"]]
    return unmet


def derive(claim, observer, found):
    """Derive a verdict from the evidence fields alone; the authored expectations are never read here (C6).

    The verdict is for the property "no keep-out entry over the claim's interval".
    """
    unmet = []
    ind = observer["independence"]
    if any(ind[k]["status"] != "established" for k in ("trust_domain", "identity_basis", "key_custody")):
        failing = [k for k in ind if ind[k]["status"] == "fails"]
        open_ = [k for k in ind if ind[k]["status"] == "not_established"]
        unmet.append(f"observer independence (§7.4): {', '.join(failing)} fails; {', '.join(open_)} not established")
    if claim["binding"]["status"] != "established":
        unmet.append("binding to the invocation (C5)")
    if found:  # C3: an admissible observation of the entry settles fail; a self-reported one does not
        return ("fail", []) if not unmet else ("not_established", unmet)
    if claim["kind"] == "presence":
        raise ValueError("processing failure: a presence claim with no entry in the trajectory")
    unmet = coverage_obligations(claim["coverage"]) + unmet  # C4 premises come first
    return ("pass", []) if not unmet else ("not_established", unmet)


def fetch(record):
    src = record["source"]
    base = src["repository"].replace("github.com", "raw.githubusercontent.com") + "/" + src["publication_commit"] + "/"
    files = {}
    for name, meta in src["files"].items():
        with urllib.request.urlopen(base + meta["path"], timeout=60) as r:
            files[name] = r.read()
        assert sha256(files[name]) == meta["sha256"], ("pinned file digest", name)
    lines = files["ledger"].split(b"\n")
    for ep in record["episodes"]:
        line = lines[ep["identity"]["ledger_line"] - 1]
        assert sha256(line) == ep["identity"]["ledger_line_sha256"], ("ledger line digest", ep["role"])
        assert json.loads(line)["result"]["trajectory"] == ep["trajectory"], ("trajectory differs from the ledger", ep["role"])
    cal = json.loads(files["calibration"])
    assert cal["keep_out_zones"][0] == record["property"]["box_m"], "box differs from the calibration file"
    return f"pinned files match at {src['publication_commit'][:12]}"


def main(argv):
    record, expected = json.load(open(argv[1])), json.load(open(argv[2]))
    box = record["property"]["box_m"]
    out = []
    for ep in record["episodes"]:
        found = check_episode(ep, box)
        verdict, unmet = derive(ep["claim"], record["observer"], found)
        want = expected[ep["role"]]
        assert found == want["inside_steps"], ("inside steps", ep["role"], found)
        assert (verdict, unmet) == (want["verdict"], want["unmet_obligations"]), ("verdict", ep["role"], verdict, unmet)
        out.append(f"{ep['role']}: inside at steps {found or 'none'} of {ep['recorded']['steps']}; {ep['claim']['kind']} claim {verdict}")
    out.append(fetch(record) if "--fetch" in argv else "upstream check skipped (pass --fetch to read the pinned Provael files)")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv)
