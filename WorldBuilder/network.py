"""Grafo topológico OSM. No conecta cruces que carezcan de un nodo común."""

import heapq
import math
from collections import defaultdict


def build(world):
    nodes = {}
    links = []
    for f in world.of("road"):
        ids = f.attrs["nodes"]
        for key, point in zip(ids, f.shape.coords, strict=True):
            xy = [round(x, 3) for x in point]
            if nodes.setdefault(key, xy) != xy:
                raise ValueError(f"Nodo {key} con más de una posición")
        for a, b in zip(ids, ids[1:], strict=False):
            length = math.dist(nodes[a], nodes[b])
            if length < 0.001:
                continue
            links.append(
                {
                    "a": a,
                    "b": b,
                    "way": f.id,
                    "length_m": round(length, 3),
                    "car": f.attrs["motor"],
                    "walk": f.attrs["foot"],
                    "direction": f.attrs["direction"],
                }
            )
    return {"nodes": nodes, "edges": links}


def adjacency(graph, mode="walk", weak=False):
    if mode not in ("walk", "car"):
        raise ValueError("Modo desconocido")
    result = defaultdict(list)
    for edge in graph["edges"]:
        if not edge[mode]:
            continue
        a, b, d = edge["a"], edge["b"], edge["length_m"]
        if a not in graph["nodes"] or b not in graph["nodes"] or d <= 0:
            raise ValueError("Grafo con referencias huérfanas o distancias negativas")
        direction = edge["direction"] if mode == "car" and not weak else 0
        if direction >= 0:
            result[a].append((b, d))
        if direction <= 0:
            result[b].append((a, d))
    return result


def connectivity(graph, mode="walk"):
    links = adjacency(graph, mode, weak=True)
    remaining = set(links)
    sizes = []
    while remaining:
        todo = [remaining.pop()]
        size = 0
        while todo:
            n = todo.pop()
            size += 1
            for other, _ in links[n]:
                if other in remaining:
                    remaining.remove(other)
                    todo.append(other)
        sizes.append(size)
    return {
        "nodes": len(links),
        "weak_components": len(sizes),
        "largest_component": max(sizes, default=0),
        "edges": sum(map(len, links.values())) // 2,
    }


def route(graph, start, end, mode="walk"):
    """Dijkstra en metros. Se respeta el sentido de los vehículos y el acceso peatonal."""
    links = adjacency(graph, mode)
    if start not in graph["nodes"] or end not in graph["nodes"]:
        raise ValueError("Nodo no presente en la región")
    queue = [(0, start)]
    distance = {start: 0}
    prev = {}
    while queue:
        cost, key = heapq.heappop(queue)
        if key == end:
            path = [key]
            while path[-1] != start:
                path.append(prev[path[-1]])
            return path[::-1], round(cost, 3)
        if cost > distance[key]:
            continue
        for other, length in links[key]:
            new = cost + length
            if new < distance.get(other, math.inf):
                distance[other] = new
                prev[other] = key
                heapq.heappush(queue, (new, other))
    return [], None
