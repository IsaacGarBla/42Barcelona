from __future__ import annotations
from collections import defaultdict, deque
from typing import NamedTuple
import sys


# Defines a type
class HubTime(NamedTuple):
    """Represents a hub at a specific simulation turn.

    This structure is used by the time-expanded flow graph.
    Each hub is duplicated for every simulation turn and split
    into an IN and OUT node to enforce hub capacity constraints.

    Attributes:
        hub_name: Name of the hub.
        time: Simulation turn associated with the hub.
        in_out: Node type, either "IN" or "OUT".
    """

    hub_name:    str
    time:   int
    in_out: str     # Values 'IN' or 'OUT'


class Path(NamedTuple):
    """Represents an augmenting path in the network.

    Attributes:
        hubs: Ordered list of visited HubTime nodes.
        bottleneck: Minimum  capacity along the path.
    """

    hubs:           list[HubTime]
    bottleneck:     int


class Edge:
    """Represents a directed edge in the flow graph.

    Each edge stores its destination node, capacity, current flow,
    reverse edge, and pathfinding priority flag.
    """

    _to:        HubTime
    _capacity:  int
    _flow:      int
    _reverse:   Edge
    _priority:  bool

    def __init__(self, to: HubTime, capacity: int,
                 priority: bool = False) -> None:
        """Initializes a flow graph edge.

        Args:
            to: Destination HubTime.
            capacity: Maximum edge capacity.
            priority: Indicates whether the edge should be preferred
            during pathfinding.
        """

        self._to = to
        self._capacity = capacity
        self._flow = 0
        self._priority = priority

    @property
    def to(self) -> HubTime:
        return self._to

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def flow(self) -> int:
        return self._flow

    @flow.setter
    def flow(self, value: int) -> None:
        self._flow = value

    @property
    def reverse(self) -> 'Edge':
        return self._reverse

    @reverse.setter
    def reverse(self, value: 'Edge') -> None:
        self._reverse = value

    @property
    def priority(self) -> bool:
        return self._priority

    @priority.setter
    def priority(self, value: bool) -> None:
        self._priority = value

    @property
    def residual_capacity(self) -> int:
        return self._capacity - self._flow


class FlowGraph:
    """Network used by the max-flow algorithm.

    The graph is represented as an adjacency list where each node
    is a HubTime instance and edges track capacities and residual
    flow information.

    The graph supports BFS path discovery and flow augmentation,
    forming the core of the Edmonds-Karp implementation.
    """

    _graph: dict[HubTime, list[Edge]]
    _turns: int

    def __init__(self) -> None:
        self._graph = defaultdict(list)
        self._turns = 0

    @property
    def flow_graph(self) -> dict[HubTime, list[Edge]]:
        return self._graph

    @property
    def turns(self) -> int:
        return self._turns

    @turns.setter
    def turns(self, value: int) -> None:
        self._turns = value

    def add_edge(self, source: HubTime,
                 target: HubTime, capacity: int,
                 priority: bool = False) -> None:
        """Adds a residual edge pair to the graph.

        A forward edge and its reverse residual edge are created.
        Duplicate edges are ignored.

        Args:
            source: Source node.
            target: Destination node.
            capacity: Edge capacity.
            priority: Indicates if the edge should be preferred
            during pathfinding.
        """

        forw:   Edge = Edge(target, capacity, priority)
        back:   Edge = Edge(source, 0, priority)

        forw.reverse = back
        back.reverse = forw

        # Check if the Edge doesn't exists yet.
        if not any(
                edge.to == target
                for edge in self._graph[source]
        ):
            self._graph[source].append(forw)
            self._graph[target].append(back)

    def neighbors(self,
                  source: HubTime) -> list[Edge]:
        """Returns all outgoing edges for a node.

        Args:
            source: Source node.

        Returns:
            List of outgoing edges.
        """

        return self._graph.get(source, [])

    def hubs(self) -> list[HubTime]:
        return list(self._graph.keys())

    def dump(self) -> None:
        """Prints the graph adjacency list.

        Intended for debugging purposes.
        """

        for source, edges in self._graph.items():
            for edge in edges:
                print(f"{source} -> {edge.to} "
                      f"(cap={edge.capacity})")

    def _construct_path(self,
                        parents: dict[HubTime, tuple[HubTime, Edge]],
                        source: HubTime,
                        target: HubTime) -> Path:
        """Builds an augmenting path from BFS results.

        Traverses the parent dictionary backwards from target to source
        and computes the bottleneck capacity.

        Args:
            parents: Parent relationships produced by BFS.
            source: Source node.
            target: Target node.

        Returns:
            A Path instance containing the discovered route and its
            bottleneck capacity. Returns an empty path if no valid path
            exists.
        """

        path:         list[HubTime] = []
        current:        HubTime = target
        bottle_neck:    int = sys.maxsize

        while current != source and current in parents:
            path.append(current)
            parent, edge = parents[current]
            bottle_neck = min(bottle_neck, edge.residual_capacity)
            current = parent
        if current == source:
            path.append(source)
            path.reverse()
            return Path(path, bottle_neck)
        return Path([], 0)

    def _bfs(self, source: HubTime, target: HubTime) -> \
            None | dict[HubTime, tuple[HubTime, Edge]]:
        """Performs a breadth-first search on the graph.

        Priority edges are explored before non-priority edges.

        Args:
            source: Source node.
            target: Destination node.

        Returns:
            A parent dictionary describing the discovered path,
            or None if the target is unreachable.
        """

        stack:          deque[HubTime] = deque()
        current_hub:    HubTime
        next_hub:       HubTime
        parents:        dict[HubTime, tuple[HubTime, Edge]] = {}
        visited:        set[HubTime] = set()
        priority_neig:  list[Edge]

        stack.append(source)
        visited.add(source)
        while stack:
            current_hub = stack.popleft()

            if current_hub == target:
                return parents
            priority_neig = sorted(self.neighbors(current_hub),
                                   key=lambda e:
                                   e.priority is False)
            for edge in priority_neig:

                if edge.residual_capacity <= 0:
                    # Edge satured.
                    continue
                next_hub = edge.to
                if next_hub not in visited:
                    visited.add(next_hub)
                    parents[next_hub] = (current_hub, edge)
                    stack.append(next_hub)
        return None

    def find_path(self, source: HubTime, target: HubTime) -> \
            None | Path:
        """Finds an augmenting path in the residual network.

        Args:
            source: Source node.
            target: Destination node.

        Returns:
            A Path instance if a route exists, otherwise None.
        """

        parents:    dict[HubTime, tuple[HubTime, Edge]] | None

        parents = self._bfs(source, target)
        if parents is not None:
            return self._construct_path(parents, source, target)
        return None

    def flow(self, path: list[HubTime], flow: int) -> None:
        """Augments flow along a path.

        Updates forward and reverse residual edges.

        Args:
            path: Sequence of nodes forming the route.
            flow: Amount of flow to push through the route.
        """

        for i in range(0, len(path) - 1):
            for edge in self._graph[path[i]]:
                if edge.to == path[i + 1]:
                    edge.flow += flow
                    edge.reverse.flow -= flow
                    break

    def reset_flow(self) -> None:
        """Resets all edge flows to zero.

        Used when re-evaluating the same network for a different
        simulation horizon.
        """

        for list_edges in self._graph.values():
            for edge in list_edges:
                edge.flow = 0
