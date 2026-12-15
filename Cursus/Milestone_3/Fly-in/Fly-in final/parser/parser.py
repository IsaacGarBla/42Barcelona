from enum import Enum
import regex

from errors import ParseException, GraphException
from graph import Graph, Hub
from common import Colour, Coordinate, ZoneType


class Parser:
    """Parses Fly-in map files and builds a graph representation.

    The parser validates the input syntax, creates hubs and
    connections, and ensures that all project constraints are
    satisfied before solving the simulation.
    """

    class _State(Enum):
        """Represents the parser state machine.

        The parser processes the file sequentially and transitions
        through these states to enforce the required input file
        structure.
        """

        READ_NUMBER_DRONES = 0
        READ_START_HUB = 1
        READ_HUBS = 2
        READ_END_HUB = 3
        READ_CONNECTIONS = 4

    class _Pattern(Enum):
        """Collection of regular expressions used by the parser.

        Each pattern is responsible for validating and extracting
        specific elements of the input file, such as hubs,
        coordinates, metadata, and connections.
        """

        DRONES = r"^nb_drones:\s*"
        NB_DRONES = r"(?P<nb_drones>\+?[0-9]+)\s*$"
        START_HUB = r"^start_hub:\s+"
        END_HUB = r"^end_hub:\s+"
        HUB = r"^hub:\s+"
        HUB_NAME = r"(?P<hub_name>[^-\s]+)\s+"
        COORDINATES = r"(?P<x>[-+]?[0-9]+)\s+(?P<y>[-+]?[0-9]+)\s*"
        METADATA = (r"(\["
                    r"(?=\s*([^\]]*?\bcolor=(?P<color>[a-zA-Z]+)\b)?)"
                    r"(?=\s*([^\]]*?\bmax_drones="
                    r"(?P<max_drones>[0-9]+)\b)?)"
                    r"[^\]]*\])?\s*$")
        EX_METADATA = (r"(\["
                       r"(?=\s*([^\]]*?\bzone=(?P<zone>priority|"
                       r"normal|blocked|restricted)\b)?)"
                       r"(?=\s*([^\]]*?\bcolor=(?P<color>[a-zA-Z]+)\b)?)"
                       r"(?=\s*([^\]]*?\bmax_drones="
                       r"(?P<max_drones>[0-9]+)\b)?)"
                       r"[^\]]*\])?\s*$")
        CONN = r"^connection:\s+"
        CONN_NAME = (r"(?P<hub_name1>[^-\s]+)\-"
                     r"(?P<hub_name2>[^-\s]+)\s*")
        CONN_CAPACITY = (r"(\[\s*max_link_capacity=(?P<capacity>"
                         r"\+?[0-9]+)\s*\])?\s*$")

    @staticmethod
    def _process_nb_drones(line: str, n_line: int,
                           g: Graph) -> None:
        """Parses the drone count definition.

        Validates and extracts the number of drones from the first
        line of the input file.

        Args:
            line: Input line to parse.
            n_line: Source file line number.
            g: Graph being constructed.

        Raises:
            ParseException: If the line format is invalid.
        """

        col:    int = 0

        tokens = regex.match(Parser._Pattern.DRONES.value,
                             line, pos=col, partial=True)
        if tokens is None:
            raise ParseException("'nb_drones' was expected.", n_line, col)

        col = tokens.end()
        tokens = regex.match(Parser._Pattern.NB_DRONES.value,
                             line, pos=col)
        if tokens is None:
            raise ParseException("Drone number was "
                                 "expected. Negative numbers "
                                 "aren't allowed.", n_line, col)
        g.nb_drones = int(tokens.group("nb_drones"))
        if g.nb_drones == 0:
            raise ParseException("Drone number must be 1 o greater.",
                                 n_line, col)

    @staticmethod
    def _process_start_hub(line: str, n_line: int,
                           g: Graph) -> None:
        """Parses the start hub definition.

        Creates the start hub and inserts it into the graph.

        Args:
            line: Input line to parse.
            n_line: Source file line number.
            g: Graph being constructed.

        Raises:
            ParseException: If the line contains invalid syntax
                            or graph constraints are violated.
        """

        col:        int = 0
        hub_name:   str
        coord:      Coordinate
        color:      str = Colour.RESET
        zone:       ZoneType = ZoneType.INI

        tokens = regex.match(Parser._Pattern.START_HUB.value,
                             line, pos=col, partial=True)
        if tokens is None:
            raise ParseException("'start_hub' was expected.", n_line, col)

        col = tokens.end()
        tokens = regex.match(Parser._Pattern.HUB_NAME.value,
                             line, pos=col, partial=True)
        if tokens is None:
            raise ParseException("Wrong start hub name.", n_line, col)

        hub_name = tokens.group("hub_name")
        col = tokens.end()
        tokens = regex.match(Parser._Pattern.COORDINATES.value,
                             line, pos=col, partial=True)
        if tokens is None:
            raise ParseException("Hub coordinates were expected.", n_line, col)

        coord = Coordinate(int(tokens.group("x")),
                           int(tokens.group("y")))
        col = tokens.end()
        tokens = regex.match(Parser._Pattern.METADATA.value,
                             line, pos=col)
        if tokens is None:
            raise ParseException("Wrong metadata for start hub.", n_line, col)

        if tokens.group("color"):
            color = tokens.group("color").lower()
        try:
            g.add_hub(Hub(hub_name,
                          coord, zone, g.nb_drones, color))
            g.start_hub = hub_name
        except GraphException as e:
            raise ParseException(str(e), n_line, col)

    @staticmethod
    def _process_hub(line: str, n_line: int,
                     g: Graph) -> None:
        """Parses a regular hub definition.

        Extracts hub attributes, metadata and capacity settings,
        then creates the corresponding graph node.

        Args:
            line: Input line to parse.
            n_line: Source file line number.
            g: Graph being constructed.

        Raises:
            ParseException: If the hub definition is invalid.
        """

        col:        int = 0
        hub_name:   str
        coord:      Coordinate
        color:      str = Colour.RESET
        zone:       ZoneType = ZoneType.NORMAL
        max_drones: int = 1

        tokens = regex.match(Parser._Pattern.HUB.value,
                             line, pos=col, partial=True)
        if tokens is None:
            raise ParseException("'hub' or 'end_hub' was expected.",
                                 n_line, col)

        col = tokens.end()
        tokens = regex.match(Parser._Pattern.HUB_NAME.value,
                             line, pos=col, partial=True)
        if tokens is None:
            raise ParseException("Hub name was expected.", n_line, col)

        hub_name = tokens.group("hub_name")
        col = tokens.end()
        tokens = regex.match(Parser._Pattern.COORDINATES.value,
                             line, pos=col, partial=True)
        if tokens is None:
            raise ParseException("Hub coordinates were expected.", n_line, col)

        coord = Coordinate(int(tokens.group("x")),
                           int(tokens.group("y")))
        col = tokens.end()
        tokens = regex.match(Parser._Pattern.EX_METADATA.value,
                             line, pos=col)
        if tokens is None:
            raise ParseException("Wrong metadata for hub.", n_line, col)

        if tokens.group("color"):
            color = tokens.group("color").lower()
        if tokens.group("zone"):
            zone = ZoneType[tokens.group("zone").upper()]
        if tokens.group("max_drones"):
            max_drones = int(tokens.group("max_drones"))
        try:
            g.add_hub(Hub(hub_name, coord, zone, max_drones, color))
        except GraphException as e:
            raise ParseException(str(e), n_line, col)

    @staticmethod
    def _process_end_hub(line: str,  n_line: int,
                         g: Graph) -> None:
        """Parses the end hub definition.

        Creates the destination hub and inserts it into the graph.

        Args:
            line: Input line to parse.
            n_line: Source file line number.
            g: Graph being constructed.

        Raises:
            ParseException: If the line contains invalid syntax
                            or graph constraints are violated.
        """

        col:        int = 0
        hub_name:   str
        coord:      Coordinate
        color:      str = Colour.RESET
        zone:       ZoneType = ZoneType.INI

        tokens = regex.match(Parser._Pattern.END_HUB.value,
                             line, pos=col, partial=True)
        if tokens is None:
            raise ParseException("'hub' or 'end_hub' was expected.",
                                 n_line, col)

        col = tokens.end()
        tokens = regex.match(Parser._Pattern.HUB_NAME.value,
                             line.strip(), pos=col, partial=True)
        if tokens is None:
            raise ParseException("Start hub name was expected.", n_line, col)

        hub_name = tokens.group("hub_name")
        col = tokens.end()
        tokens = regex.match(Parser._Pattern.COORDINATES.value,
                             line, pos=col, partial=True)
        if tokens is None:
            raise ParseException("End hub coordinates were expected.",
                                 n_line, col)

        coord = Coordinate(int(tokens.group("x")),
                           int(tokens.group("y")))
        col = tokens.end()
        tokens = regex.match(Parser._Pattern.METADATA.value,
                             line, pos=col)
        if tokens is None:
            raise ParseException("Wrong metadata for end hub.", n_line, col)

        if tokens.group("color"):
            color = tokens.group("color").lower()
        try:
            g.add_hub(Hub(hub_name,
                          coord, zone, g.nb_drones, color))
            g.end_hub = hub_name
        except GraphException as e:
            raise ParseException(str(e), n_line, col)

    @staticmethod
    def _process_connection(line: str, n_line: int,
                            g: Graph) -> None:
        """Parses a connection definition.

        Extracts hub names and connection metadata before creating
        a bidirectional edge between the corresponding hubs.

        Args:
            line: Input line to parse.
            n_line: Source file line number.
            g: Graph being constructed.

        Raises:
            ParseException: If the connection is invalid or
                            violates graph constraints.
        """

        col:        int = 0
        conn_name:  tuple[str, str]
        capacity:   int = 1

        tokens = regex.match(Parser._Pattern.CONN.value,
                             line, pos=col, partial=True)
        if tokens is None:
            raise ParseException("'connection' was expected.", n_line, col)

        col = tokens.end()
        tokens = regex.match(Parser._Pattern.CONN_NAME.value,
                             line, pos=col, partial=True)
        if tokens is None:
            raise ParseException("Wrong connection name.",
                                 n_line, col)

        conn_name = (tokens.group("hub_name1"), tokens.group("hub_name2"))
        col = tokens.end()
        tokens = regex.match(Parser._Pattern.CONN_CAPACITY.value,
                             line, pos=col)
        if tokens is None:
            raise ParseException("Wrong connection capacity.",
                                 n_line, col)

        if tokens.group("capacity"):
            capacity = int(tokens.group("capacity"))
        try:
            g.add_connection(conn_name[0],
                             conn_name[1],
                             capacity)
        except GraphException as e:
            raise ParseException(str(e), n_line, col)

    @staticmethod
    def parse(file_path: str) -> Graph:
        """Parses a Fly-in map file.

        The parser validates the complete file structure, creates
        all hubs and connections, and returns a fully initialized
        graph ready to be solved.

        Expected file order:
            1. Number of drones.
            2. Start hub.
            3. Regular hubs.
            4. End hub.
            5. Connections.

        Args:
            file_path: Path to the map file.

        Returns:
            A fully populated graph instance.

        Raises:
            ParseException: If the input file contains syntax
                            errors or invalid configuration values.
            OSError: If the file cannot be opened.
        """

        state:              Parser._State = Parser._State.READ_NUMBER_DRONES
        n_line:             int = 0
        new_graph:          Graph = Graph()
        line_processed:     bool

        # Open file for reading
        with open(file_path, 'r') as file:
            for line in file:
                n_line += 1
                line = line.strip()
                # Skip comments and blank lines
                if not line or line.startswith("#"):
                    continue
                line_processed = False
                while not line_processed:
                    line_processed = True
                    match state:
                        case Parser._State.READ_NUMBER_DRONES:
                            Parser._process_nb_drones(line, n_line, new_graph)
                            state = Parser._State.READ_START_HUB
                        case Parser._State.READ_START_HUB:
                            Parser._process_start_hub(line, n_line, new_graph)
                            state = Parser._State.READ_HUBS
                        case Parser._State.READ_HUBS:
                            if line.startswith("hub"):
                                Parser._process_hub(line, n_line, new_graph)
                            else:
                                line_processed = False
                                state = Parser._State.READ_END_HUB
                        case Parser._State.READ_END_HUB:
                            Parser._process_end_hub(line, n_line, new_graph)
                            state = Parser._State.READ_CONNECTIONS
                        case Parser._State.READ_CONNECTIONS:
                            Parser._process_connection(line, n_line, new_graph)
        return new_graph
