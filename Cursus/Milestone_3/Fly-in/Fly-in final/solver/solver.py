from common import (Colour, ZoneType, MAX_TRAVEL_TIME)
from graph import Graph, Hub
from errors import GraphException
from flow_graph import FlowGraph, HubTime, Path
from typing import Final, NamedTuple
import sys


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


class Solver:
    _graph:         Graph
    _flow_graph:    FlowGraph

    def __init__(self, g: Graph) -> None:
        self._graph = g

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
                                  HubTime(self._graph.start_hub, 0, "IN"),
                                  self._graph.hubs[self._graph.start_hub].
                                  capacity)

        for t in range(nb_turns + 1):
            self._flow_graph.add_edge(HubTime(self._graph.end_hub, t, "IN"),
                                      END_HUBTIME,
                                      self._graph.nb_drones)

        for hub in self._graph._hubs.values():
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
                    neighbor = self._graph.hubs[neighbor_name]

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
            self._flow_graph.add_edge(HubTime(self._graph.end_hub, t, "IN"),
                                      END_HUBTIME,
                                      self._graph.nb_drones)

        for hub in self._graph._hubs.values():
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
                    neighbor = self._graph.hubs[neighbor_name]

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
        if total_flow >= self._graph.nb_drones:
            return (solution)
        return None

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
        max_turns:          int = (len(self._graph._hubs) * self._graph.
                                   nb_drones * 2)

        if not self._graph.has_solution():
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
                    self._graph.hubs[dr_mov.movements[step + 1]].colour)
                   if dr_mov.movements[step + 1] in self._graph.hubs
                    else Colour.RESET}"
                f"{Colour.BOLD
                   if dr_mov.movements[step + 1] in self._graph.hubs and
                    self._graph.hubs[dr_mov.movements[step + 1]].zone_type ==
                    ZoneType.RESTRICTED
                    else ''}"
                f"{Colour.ITALIC
                   if dr_mov.movements[step + 1] in self._graph.hubs and
                    self._graph.hubs[dr_mov.movements[step + 1]].zone_type ==
                    ZoneType.PRIORITY
                    else ''}"
                f"{dr_mov.movements[step + 1]}{Colour.RESET}"
                for dr_mov in sol.movements.drone_movements
                if step + 1 in dr_mov.movements
                )
            print(output)
        print(f"\nTotal steps: {Colour.BOLD}{sol.steps}{Colour.RESET}")
