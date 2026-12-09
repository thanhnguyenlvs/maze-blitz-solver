import os
import sys

# Fast exact shortest-path solver for 64 grid mazes.
# Reads the single batch file in /input/<id>.in and writes answers to
# /output/<id>.out (one line per maze: fewest 4-directional steps from
# 'S' to 'E', or -1 if unreachable). Falls back to stdin/stdout only
# when /input holds no file (the public sample check).
# BFS, layer by layer, over a flat grid padded with walls; no dicts,
# sets or (row, col) pairs on the hot path.

_TABLE = bytes(1 if i == 35 else 0 for i in range(256))  # '#' -> 1, else 0


def solve_all(data):
    toks = data.split()
    if not toks:
        return []
    t = int(toks[0])
    pos = 1
    out = []
    for _ in range(t):
        r = int(toks[pos])
        c = int(toks[pos + 1])
        pos += 2
        w = c + 2
        # Flat grid, padded with a wall border; 0 = open, 1 = wall.
        parts = [b"\x01" * w]
        s = -1
        e = -1
        for ri in range(r):
            row = toks[pos]
            pos += 1
            j = row.find(b"S")
            if j >= 0:
                s = (ri + 1) * w + j + 1
            j = row.find(b"E")
            if j >= 0:
                e = (ri + 1) * w + j + 1
            parts.append(b"\x01" + row.translate(_TABLE) + b"\x01")
        parts.append(b"\x01" * w)
        grid = b"".join(parts)
        visited = bytearray(len(grid))
        visited[s] = 1
        frontier = [s]
        depth = 0
        ans = -1
        while frontier:
            nxt = []
            depth += 1
            for u in frontier:
                for v in (u - w, u + w, u - 1, u + 1):
                    if not visited[v] and grid[v] == 0:
                        if v == e:
                            ans = depth
                            frontier = None
                            break
                        visited[v] = 1
                        nxt.append(v)
                if frontier is None:
                    break
            if frontier is None:
                break
            frontier = nxt
        out.append(ans)
    return out


def main():
    # The harness exposes each mount through an env var as well as its
    # container path: MAKEFUN_INPUT_DIR is /input in docker, and a temp
    # host path under the process driver. Use the env var when set.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_path = None
    out_name = None
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    ins = [n for n in names if n.endswith(".in")]
    if ins:
        in_path = os.path.join(in_dir, ins[0])
        out_name = ins[0][:-3] + ".out"
        with open(in_path, "rb") as f:
            data = f.read()
        answers = solve_all(data)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, out_name), "wb") as f:
            f.write("\n".join(str(a) for a in answers).encode())
            f.write(b"\n")
    else:
        data = sys.stdin.buffer.read()
        answers = solve_all(data)
        sys.stdout.write("\n".join(str(a) for a in answers))
        if answers:
            sys.stdout.write("\n")


if __name__ == "__main__":
    main()
