from common import (Coordinate, ZoneType)
from errors import GraphException
from collections import deque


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

    def _exists_coordinate(self, coor: Coordinate) -> bool:
        for hub in self.hubs.values():
            if coor == hub.position:
                return True
        return False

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
        if self._exists_coordinate(new_hub.position):
            raise GraphException(f"[GRAPH ERROR 6 - Adding-hub] "
                                 f"Node '{new_hub.name}' "
                                 f"can't be added because there is already "
                                 f"a node with de same coordinates.")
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
            raise GraphException(f"[GRAPH ERROR 7 - Adding-connection] "
                                 f"Node '{node1_name}'"
                                 f" doesn-t exist in the graph.")
        if node2_name not in self._hubs:
            raise GraphException(f"[GRAPH ERROR 7 - Adding-connection] "
                                 f"Node '{node2_name}'"
                                 f" doesn-t exist in the graph.")
        if self._exists_connection(node1_name, node2_name):
            raise GraphException(f"[GRAPH ERROR 8 - Adding-connection] "
                                 f"Connetion between"
                                 f" '{node1_name}' and '{node2_name}' can't "
                                 f"be added because it already exists.")
        self._hubs[node1_name].add_connection(node2_name, conn)
        self._hubs[node2_name].add_connection(node1_name, conn)

    def has_solution(self) -> bool:
        """Checks whether the graph is solvable.
 
        The check ignores scheduling and verifies only that a valid
        route exists between start and end hubs.
 
        Returns:
            True if the graph is connected and solvable,
            False otherwise.
        """

        stack:          deque[str] = deque()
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
