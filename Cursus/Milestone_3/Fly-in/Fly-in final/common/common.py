from enum import Enum
from dataclasses import dataclass

MAX_TRAVEL_TIME: int = 2


class ZoneType(Enum):
    INI = 0
    NORMAL = 1
    BLOCKED = 2
    RESTRICTED = 3
    PRIORITY = 4
    END = 6

    @staticmethod
    def get_zone_type(zone: str) -> int:
        """ Returns the zone_type enum value based on the string input.
            Args:
                zone: string with de zone_type.
            Returns:
                The enum value or -1 if the string don't
                math any defined zone_type.
        """

        if zone.upper() in ZoneType.__members__:
            return ZoneType[zone.upper()].value
        return -1


class Colour:
    RESET:      str = "\033[0m"
    BOLD:       str = "\033[1m"
    ITALIC:     str = "\033[3m"
    UNDERLINE:  str = "\033[4m"

    COLORS:     dict[str, str] = {
        "red":      "\033[31m",
        "green":    "\033[32m",
        "yellow":   "\033[93m",
        "blue":     "\033[34m",
        "gray":     "\033[90m",
        "orange":   "\033[38;5;208m",
        "cyan":     "\033[36m",
        "purple":   "\033[35m",
        "brown":    "\033[38;5;94m",
        "lime":     "\033[38;5;118m",
        "magenta":  "\033[95m",
        "gold":     "\033[38;5;220m",
        "black":    "\033[30m",
        "maroon":   "\033[38;5;124m",
        "darkred":  "\033[38;5;88m",
        "violet":   "\033[38;5;177m",
        "crimson":  "\033[38;5;197m",
    }

    @staticmethod
    def get_colour(colour: str) -> str:
        """ Returns the ANSI color code for a color name.
            Args:
                colour: color name
            Returns:
                ANSI color escape sequence or RESET if not found.
        """

        return Colour.COLORS.get(colour, Colour.RESET)

    @classmethod
    def add_format(cls,
                   text: str,
                   color: str,
                   bold: bool = False,
                   italic: bool = False,
                   underline: bool = False) -> str:

        prefix: str

        prefix = cls.COLORS.get(color.lower(), "")
        if bold:
            prefix += cls.BOLD
        if italic:
            prefix += cls.ITALIC
        if underline:
            prefix += cls.UNDERLINE

        if not prefix:
            return text
        return f"{prefix}{text}{cls.RESET}"


@dataclass
class Coordinate:
    x:  int
    y:  int
