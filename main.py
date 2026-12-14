import os
import sys

sys.setrecursionlimit(10000)


def mis_size(adj, verts):
    """Size of a maximum independent set of the induced subgraph on verts.

    Solved as a maximum clique on the complement graph with a bitset
    branch-and-bound (Tomita-style greedy coloring bound). Vertex sets
    are Python ints used as bit masks over the local indices 0..k-1.
    """
    k = len(verts)
    if k == 0:
        return 0
    if k == 1:
        return 1
    pos = {v: i for i, v in enumerate(verts)}
    full = (1 << k) - 1
    cadj = [0] * k
    for i, v in enumerate(verts):
        mask = 0
        a = adj[v]
        for u in verts:
            if a >> u & 1:
                mask |= 1 << pos[u]
        cadj[i] = full ^ mask ^ (1 << i)

    # Greedy clique lower bound, highest complement degree first.
    best = 0
    cand = full
    for v in sorted(range(k), key=lambda x: -cadj[x].bit_count()):
        if cand >> v & 1:
            best += 1
            cand &= cadj[v]
            if not cand:
                break

    def expand(p, depth):
        nonlocal best
        order = []
        colors = []
        rest = p
        color = 0
        while rest:
            color += 1
            avail = rest
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                order.append(v)
                colors.append(color)
                rest ^= lsb
                avail ^= lsb
                avail &= ~cadj[v]
        for i in range(len(order) - 1, -1, -1):
            if depth + colors[i] <= best:
                return
            v = order[i]
            new_p = p & cadj[v]
            if new_p:
                expand(new_p, depth + 1)
            elif depth + 1 > best:
                best = depth + 1
            p ^= 1 << v

    expand(full, 0)
    return best


def cover_size(adj, n):
    # Isolated vertices are never in a minimum cover; each connected
    # component is solved on its own and the answers add up.
    seen = 0
    total = 0
    for s in range(n):
        if seen >> s & 1 or not adj[s]:
            seen |= 1 << s
            continue
        comp = []
        stack = [s]
        seen |= 1 << s
        while stack:
            v = stack.pop()
            comp.append(v)
            nb = adj[v] & ~seen
            while nb:
                lsb = nb & -nb
                seen |= lsb
                stack.append(lsb.bit_length() - 1)
                nb ^= lsb
        total += len(comp) - mis_size(adj, comp)
    return total


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        n = nums[i]
        m = nums[i + 1]
        i += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[i]
            v = nums[i + 1]
            i += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(cover_size(adj, n)))
    path = "/output/" + name[:-3] + ".out"
    try:
        with open(path, "w") as f:
            f.write("\n".join(out) + "\n")
    except FileNotFoundError:
        os.makedirs("/output", exist_ok=True)
        with open(path, "w") as f:
            f.write("\n".join(out) + "\n")


main()
