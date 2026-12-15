try:
    import sys
    from parser import Parser
    from graph import Graph
    from solver import Solver
    from errors import ParseException, GraphException
except Exception as e:
    print("[ERROR import module] -> ", e)
    print("Yoy have to install de modules with "
          "'pip install [module names] or type "
          "'make install' before running.")
    sys.exit(1)


def parameters_ok(param: list[str]) -> int:
    """
    Checks if there is only one parameter (the name of the file
    with the map) and it really exists.

    Arg:
        param: list of parameters in the command line

    Return:
        0: if parameters are OK.
        1: if the number of parameters is different of zero.
        2: the filename doesn't exists.
    """
    if len(param) != 2:
        return 1
    try:
        with open(param[1], 'r'):
            return 0
    except (FileNotFoundError, PermissionError,
            IsADirectoryError, FileExistsError):
        return 2
    return 0


if __name__ == "__main__":
    new_graph:  Graph
    solver:     Solver

    match parameters_ok(sys.argv):
        case 0:
            try:
                new_graph = Parser.parse(sys.argv[1])
                solver = Solver(new_graph)
                solver.show_solution()
            except (ParseException, GraphException) as exception:
                print(exception)
        case 1:
            print("Wrong parameters.\nThe correct syntax is:\n"
                  "   python3 fly_in.py <file_network>\n\n"
                  "Where file_network = the path to the file "
                  "that contains the description of the "
                  "networt to be resolved.")
        case 2:
            print(f"Wrong file_name <{sys.argv[1]}>.\n"
                  f"The file doesn't exist or it is not accessible.")
