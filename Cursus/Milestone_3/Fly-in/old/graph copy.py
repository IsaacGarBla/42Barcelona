from common import (Coordinate, Colour, ZoneType, MAX_TRAVEL_TIME)
from errors import GraphException
from flow_graph import FlowGraph, HubTime, Path
from typing import Final, NamedTuple
import sys
from collections import deque

# Defines start and end  HubTime
START_HUBTIME: Final[HubTime] = HubTime("## START ##", -1, "OUT")
END_HUBTIME: Final[HubTime] = HubTime("## END ##", -1, "IN")


class DroneMovement(NamedTuple):
    """Stores the movements performed by a single drone.

    Attributes:
        n_drone: Unique drone identifier.
        movements: Dictionary mapping simulation turns to the
            corresponding destination hub or connection name.
    """

    n_drone:    int
    movements:       dict[int, str]


class TableMovements(NamedTuple):
    """Stores the movements of all drones during the simulation.

    The structure is used to generate the final simulation output,
    where each drone movement is displayed turn by turn.

    Attributes:
        drone_movements: List containing the movement history of
                         every drone.
    """

    drone_movements:    list[DroneMovement]


class Solution(NamedTuple):
    """Represents the final solution of a graph instance.

    Attributes:
        movements: Complete movement table for all drones.
        steps: Total number of simulation turns required to
            deliver all drones.
    """

    movements:  TableMovements
    steps:  int


class Connection:
    """Represents a bidirectional connection between two hubs.

    Connections limit the number of drones that may traverse them
    simultaneously.
    """

    _capacity:  int
    _occupacy:  int

    def __init__(self, max_cap: int = 1, occupacy: int = 0) -> None:
        """Creates a connection.

        Args:
            max_cap: Maximum connection capacity.
            occupacy: Initial number of drones occupying the connection.
        """

        self._capacity = max_cap
        self._occupacy = occupacy

    @property
    def capacity(self) -> int:
        return self._capacity

    @capacity.setter
    def capacity(self, value: int) -> None:
        self._capacity = value

    @property
    def occupacy(self) -> int:
        return self._occupacy

    @occupacy.setter
    def occupacy(self, value: int) -> None:
        self._occupacy = value


class Hub:
    """Represents a zone in the drone transportation network.

    A hub may correspond to a normal, restricted, blocked,
    priority, start, or end zone. Each hub stores its spatial
    position, capacity constraints and neighboring hubs.
    """

    _name:          str
    _position:      Coordinate
    _zone_type:     ZoneType
    _colour:        str
    _capacity:      int
    _neighbors:     dict[str, Connection]
    _occupacy:      int

    def __init__(self, name: str, position: Coordinate,
                 zone: ZoneType,
                 capacity: int,
                 colour: str) -> None:
        """Creates a hub.

        Args:
            name: Unique hub name.
            position: Hub coordinates.
            zone: Zone type.
            capacity: Maximum number of drones allowed in the hub.
            colour: Visualization color.
        """

        self._name = name
        self._position = position
        self._zone_type = zone
        self._colour = colour
        self._capacity = capacity
        self._occupacy = 0
        self._neighbors = {}

    @property
    def name(self) -> str:
        return self._name

    @property
    def position(self) -> Coordinate:
        return self._position

    @property
    def zone_type(self) -> ZoneType:
        return self._zone_type

    @property
    def colour(self) -> str:
        return self._colour

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def neighbors(self) -> dict[str, Connection]:
        return self._neighbors

    def is_connected(self, neighbor_name: str) -> bool:
        """Checks whether a neighbor is already connected.

        Args:
            neighbor_name: Neighbor hub name.

        Returns:
            True if a connection exists, False otherwise.
        """

        return neighbor_name in self.neighbors

    def add_connection(self, neighbor_name: str, conn: Connection) -> None:
        """Adds a neighboring hub.

        Args:
            neighbor_name: Neighbor hub name.
            conn: Shared connection object.

        Raises:
            GraphException: If the connection already exists.
        """

        if self.is_connected(neighbor_name):
            raise GraphException(f"[GRAPH ERROR 1 - Adding-connection] "
                                 f"Connetion between '{self.name}' and "
                                 f"'{neighbor_name}' can't be "
                                 f"added because it already exists.")
        self.neighbors[neighbor_name] = conn

    def dump(self) -> None:
        """Prints hub information for debugging purposes."""

        print(f"Name: {self._name}")
        print(f"Position: {self._position.x} {self._position.y}")
        print(f"Zone type: {self._zone_type}")
        print(f"Colour: {self._colour}")
        print(f"Capacity: {self._capacity}")
        print(f"Occupacy: {self._occupacy}")
        print("  ====== NEIGHBORS =========")
        for node, con in self._neighbors.items():
            print(F"  {node}, max drones {con.capacity}")


class Graph:
    """Represents the complete drone routing problem.

    This class stores the physical graph, builds the
    time-expanded flow graph, computes optimal drone schedules
    and generates the final simulation output.
    """

    _nb_drones:     int
    _start_hub:     str
    _end_hub:       str
    _hubs:          dict[str, Hub]
    _flow_graph:    FlowGraph

    def __init__(self) -> None:
        self._nb_drones = 0
        self._start_hub = ""
        self._end_hub = ""
        self._hubs = {}

    @property
    def nb_drones(self) -> int:
        return self._nb_drones

    @nb_drones.setter
    def nb_drones(self, value: int) -> None:
        if value < 0:
            raise GraphException("[GRAPH ERROR 2 - Drone number] "
                                 "The number of "
                                 "drones can't be negative.")
        self._nb_drones = value

    @property
    def start_hub(self) -> str:
        return self._start_hub

    @start_hub.setter
    def start_hub(self, start_hub: str) -> None:
        if self._exists_node(start_hub):
            self._start_hub = start_hub
            self._hubs[start_hub]._zone_type = ZoneType.INI
            self._hubs[start_hub]._capacity = self._nb_drones
        else:
            raise GraphException(f"[GRAPH ERROR 3 - Start-hub] "
                                 f"Node '{start_hub}' "
                                 f"can't be added as start hub because "
                                 f"it doesn't exist in the graph.")

    @property
    def end_hub(self) -> str:
        return self._end_hub

    @end_hub.setter
    def end_hub(self, end_hub: str) -> None:
        if self._exists_node(end_hub):
            self._end_hub = end_hub
            self._hubs[end_hub]._zone_type = ZoneType.END
            self._hubs[end_hub]._capacity = self.nb_drones
        else:
            raise GraphException(f"[GRAPH ERROR 4 - End-hub] Node '{end_hub}' "
                                 f"can't be added as end hub because "
                                 f"it doesn't exist in the graph.")

    @property
    def hubs(self) -> dict[str, Hub]:
        return self._hubs

    def _exists_connection(self, node1_name: str, node2_name: str) -> bool:
        """Checks whether two hubs are already connected.

        Args:
            node1_name: First hub name.
            node2_name: Second hub name.

        Returns:
            True if a connection exists, False otherwise.
        """

        return (node2_name in self._hubs[node1_name].neighbors or
                node1_name in self._hubs[node2_name].neighbors)

    def _exists_node(self, node_name: str) -> bool:
        """Checks whether a hub exists in the graph.

        Args:
            node_name: Hub name.

        Returns:
            True if the hub exists, False otherwise.
        """

        return node_name in self._hubs

    def dump(self) -> None:
        """Prints the complete graph structure.

        Intended for debugging purposes.
        """

        print("=========================================")
        print(f"Number of drones: {self._nb_drones}\n")
        print(f"Start hub : {self.start_hub}")
        print(f"End hub : {self.end_hub}\n")
        print("================= HUBS ==================")
        for hub_name, hub in self._hubs.items():
            if hub_name not in (self._start_hub, self._end_hub):
                hub.dump()

    def add_hub(self, new_hub: Hub) -> None:
        """Adds a hub to the graph.

        Args:
            new_hub: Hub to be inserted.

        Raises:
            GraphException: If a hub with the same name already exists.
        """

        if self._exists_node(new_hub.name):
            raise GraphException(f"[GRAPH ERROR 5 - Adding-hub] "
                                 f"Node '{new_hub.name}' "
                                 f"can't be added because there is already "
                                 f"a node with de samen name.")
        self._hubs[new_hub.name] = new_hub

    def add_connection(self, node1_name: str,
                       node2_name: str,
                       capacity: int = 1, occupacy: int = 0) -> None:
        conn:   Connection = Connection(capacity, occupacy)
        """Creates a bidirectional connection between two hubs.

        Args:
            node1_name: First hub name.
            node2_name: Second hub name.
            capacity: Maximum connection capacity.
            occupacy: Initial connection occupancy.

        Raises:
            GraphException: If one of the hubs does not exist or
                            the connection already exists.
        """

        if node1_name not in self._hubs:
            raise GraphException(f"[GRAPH ERROR 6 - Adding-connection] "
                                 f"Node '{node1_name}'"
                                 f" doesn-t exist in the graph.")
        if node2_name not in self._hubs:
            raise GraphException(f"[GRAPH ERROR 6 - Adding-connection] "
                                 f"Node '{node2_name}'"
                                 f" doesn-t exist in the graph.")
        if self._exists_connection(node1_name, node2_name):
            raise GraphException(f"[GRAPH ERROR 7 - Adding-connection] "
                                 f"Connetion between"
                                 f" '{node1_name}' and '{node2_name}' can't "
                                 f"be added because it already exists.")
        self._hubs[node1_name].add_connection(node2_name, conn)
        self._hubs[node2_name].add_connection(node1_name, conn)

    def _create_flowgraph_new(self, nb_turns: int) -> FlowGraph:
        """Builds a time-expanded flow graph.

        The generated network models hub capacities, connection
        capacities, waiting actions and movement costs for the
        specified simulation horizon.

        Args:
            nb_turns: Maximum number of simulated turns.

        Returns:
            A newly created flow graph.
        """

        self._flow_graph:   FlowGraph = FlowGraph()
        neighbor:           Hub
        travel_turns:       int

        self._flow_graph.turns = nb_turns

        self._flow_graph.add_edge(START_HUBTIME,
                                  HubTime(self.start_hub, 0, "IN"),
                                  self._hubs[self.start_hub].capacity)

        for t in range(nb_turns + 1):
            self._flow_graph.add_edge(HubTime(self.end_hub, t, "IN"),
                                      END_HUBTIME,
                                      self.nb_drones)

        for hub in self._hubs.values():
            # Skip blocked zones.
            if hub.zone_type == ZoneType.BLOCKED:
                continue

            for t in range(nb_turns + 1):
                # Split HUBS for capacity control.
                self._flow_graph.add_edge(HubTime(hub.name, t, "IN"),
                                          HubTime(hub.name, t, "OUT"),
                                          hub.capacity,
                                          hub.zone_type == ZoneType.PRIORITY)

            for t in range(nb_turns):
                # Wait at the same hub
                self._flow_graph.add_edge(HubTime(hub.name, t, "OUT"),
                                          HubTime(hub.name, t + 1, "IN"),
                                          sys.maxsize,
                                          hub.zone_type == ZoneType.PRIORITY)
                # Go to neighbors
                for neighbor_name, conn in hub.neighbors.items():
                    neighbor = self._hubs[neighbor_name]

                    # Skip blocked zones.
                    if neighbor.zone_type == ZoneType.BLOCKED:
                        continue

                    travel_turns = (
                        MAX_TRAVEL_TIME
                        if neighbor.zone_type == ZoneType.RESTRICTED
                        else 1)
                    # Skip if total turs its bigger than
                    # the number of the turns we are trying.
                    if t + travel_turns > nb_turns:
                        continue

                    self._flow_graph.add_edge(HubTime(hub.name, t, "OUT"),
                                              HubTime(neighbor_name, t +
                                                      travel_turns,
                                                      "IN"),
                                              conn.capacity,
                                              neighbor.zone_type ==
                                              ZoneType.PRIORITY)
        return self._flow_graph

    def _extend_flow_graph(self, nb_turns: int) -> FlowGraph:
        """Extends an existing flow graph.

        Only the nodes and edges required for the additional turns
        are generated.

        Args:
            nb_turns: New simulation horizon.

        Returns:
            The extended flow graph.
        """

        for t in range(max(0, self._flow_graph.turns + 1), nb_turns + 1):
            self._flow_graph.add_edge(HubTime(self.end_hub, t, "IN"),
                                      END_HUBTIME,
                                      self.nb_drones)

        for hub in self._hubs.values():
            # Skip blocked zones.
            if hub.zone_type == ZoneType.BLOCKED:
                continue

            for t in range(max(0, self._flow_graph.turns + 1), nb_turns + 1):
                # Split HUBS for capacity control.
                self._flow_graph.add_edge(HubTime(hub.name, t, "IN"),
                                          HubTime(hub.name, t, "OUT"),
                                          hub.capacity)

            for t in range(max(0,
                               self._flow_graph.turns - MAX_TRAVEL_TIME + 1),
                           nb_turns):

                # Wait at the same hub
                self._flow_graph.add_edge(HubTime(hub.name, t, "OUT"),
                                          HubTime(hub.name, t + 1, "IN"),
                                          sys.maxsize)
                # Go to neighbors
                for neighbor_name, conn in hub.neighbors.items():
                    neighbor = self._hubs[neighbor_name]

                    # Skip blocked zones.
                    if neighbor.zone_type == ZoneType.BLOCKED:
                        continue

                    travel_turns = (
                        MAX_TRAVEL_TIME
                        if neighbor.zone_type == ZoneType.RESTRICTED
                        else 1)
                    # Skip if total turs its bigger than
                    # the number of the turns we are trying.
                    if t + travel_turns > nb_turns:
                        continue

                    self._flow_graph.add_edge(HubTime(hub.name, t, "OUT"),
                                              HubTime(neighbor_name,
                                                      t + travel_turns,
                                              "IN"),
                                              conn.capacity)
        self._flow_graph.turns = nb_turns
        return self._flow_graph

    def _solve_current_flowgraph(self) -> None | list[Path]:
        """Computes the differents path to move all the drones.

        Returns:
            The list of augmenting paths used to route all drones,
            or None if the current graph cannot carry enough flow.
        """
        solution:           list[Path]
        path:               None | tuple[list[HubTime], int]
        total_flow:         int = 0

        solution = []
        self._flow_graph.reset_flow()
        while True:
            path = self._flow_graph.find_path(START_HUBTIME, END_HUBTIME)
            if path is None:
                break
            self._flow_graph.flow(path.hubs, path.bottleneck)
            total_flow += path.bottleneck
            solution.append(path)
        if total_flow >= self.nb_drones:
            return (solution)
        return None

    def has_solution(self) -> bool:
        """Checks whether the graph is solvable.
 
        The check ignores scheduling and verifies only that a valid
        route exists between start and end hubs.
 
        Returns:
            True if the graph is connected and solvable,
            False otherwise.
        """

        stack:          deque = deque()
        current_hub:    str
        next_hub:       str
        visited:        set[str] = set()

        stack.append(self.start_hub)
        visited.add(self.start_hub)
        while stack:
            current_hub = stack.popleft()

            if current_hub == self.end_hub:
                return True
            for hub, conn in self._hubs[current_hub].neighbors.items():
                if (conn.capacity <= 0 or
                    self._hubs[hub].capacity <= 0 or
                        self._hubs[hub].zone_type == ZoneType.BLOCKED):
                    continue
                next_hub = hub
                if next_hub not in visited:
                    visited.add(next_hub)
                    stack.append(next_hub)
        return False

    def _create_output(self, paths: list[Path]) -> TableMovements:
        """Converts flow paths into simulation movements.

        Args:
            paths: Augmenting paths returned by the flow solver.

        Returns:
            A movement table containing the actions of every drone.
        """

        drone_movements:    list[DroneMovement] = []
        drone_mov:          DroneMovement
        n_drone:            int = 1
        previos_hub_t:      HubTime

        for path in paths:
            for x in range(0, path.bottleneck):
                drone_mov = DroneMovement(n_drone, {})
                n_drone += 1
                drone_movements.append(drone_mov)
            previos_hub_t = HubTime("", -1, "")
            for hub in path.hubs:
                if hub.in_out == "IN" and hub.time >= 0:
                    for x in range(n_drone - path.bottleneck - 1, n_drone - 1):
                        if hub.time - previos_hub_t.time > 1:
                            drone_movements[x].movements[hub.time - 1] = (
                                previos_hub_t.hub_name +
                                "-" +
                                hub.hub_name)
                        if previos_hub_t.hub_name != hub.hub_name:
                            drone_movements[x].movements[hub.time] = \
                                hub.hub_name
                previos_hub_t = hub
        return TableMovements(drone_movements)

    def _find_solution(self) -> Solution:
        """Searches for the minimum-turn valid solution.

        The method progressively expands the time-expanded graph
        until enough flow exists to route all drones.

        Returns:
            The optimal simulation solution.

        Raises:
            GraphException: If the graph is unsolvable or the
                            maximum turn limit is reached.
        """

        solution:           list[Path] | None = None
        turns:              int = 1
        max_turns:          int = len(self._hubs) * self._nb_drones * 2

        if not self.has_solution():
            raise GraphException("[GRAPH ERROR 8 - Solving] "
                                 "The grapf is insoluble")
        self._create_flowgraph_new(turns)
        solution = self._solve_current_flowgraph()
        while solution is None and turns <= max_turns:
            turns += 1
            self._extend_flow_graph(turns)
            solution = self._solve_current_flowgraph()
        if solution is None:
            raise GraphException("[GRAPH ERROR 9 - Solving] Maxim number "
                                 f"of turns ({max_turns})"
                                 "reached without finding a solution")
        return Solution(self._create_output(solution), turns)

    def show_solution(self) -> None:
        """Displays the final simulation.

        The output includes colored hub names and special formatting
        for restricted and priority zones.
        """

        output: str
        sol:    Solution

        sol = self._find_solution()
        print("\nThe solution for this graph is: \n"
              "=================================\n"
              f" ({Colour.BOLD}Bold){Colour.RESET})   -> Restricted zone\n"
              f" ({Colour.ITALIC}Italic{Colour.RESET})  -> Priority zone\n")

        for step in range(0, sol.steps):
            output = " ".join(
                f"D{dr_mov.n_drone}-"
                f"{Colour.get_colour(
                    self._hubs[dr_mov.movements[step + 1]].colour)
                   if dr_mov.movements[step + 1] in self._hubs
                    else Colour.RESET}"
                f"{Colour.BOLD
                   if dr_mov.movements[step + 1] in self._hubs and
                    self._hubs[dr_mov.movements[step + 1]].zone_type ==
                    ZoneType.RESTRICTED
                    else ''}"
                f"{Colour.ITALIC
                   if dr_mov.movements[step + 1] in self._hubs and
                    self._hubs[dr_mov.movements[step + 1]].zone_type ==
                    ZoneType.PRIORITY
                    else ''}"
                f"{dr_mov.movements[step + 1]}{Colour.RESET}"
                for dr_mov in sol.movements.drone_movements
                if step + 1 in dr_mov.movements
                )
            print(output)
        print(f"\nTotal steps: {Colour.BOLD}{sol.steps}{Colour.RESET}")
