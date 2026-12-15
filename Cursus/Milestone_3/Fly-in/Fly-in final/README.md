# This project has been created as part of the 42 curriculum by *igarcia-*.

# Fly-in

## Description

Fly-in is a pathfinding and scheduling project whose objective is to transport a fleet of drones from a start hub to an end hub in the minimum possible number of simulation turns.

The project simulates a network of interconnected zones represented as a graph. The routing system must respect:

- Hub occupancy limits (`max_drones`)
- Connection capacity limits (`max_link_capacity`)
- Blocked zones
- Restricted zones with increased travel cost
- Priority zones preferred during pathfinding
- Simultaneous drone movements
- Turn-by-turn scheduling constraints

The implementation is fully object-oriented and written in Python.

---

## Project Architecture

The project is divided into several main components:

### Parser

Responsible for:

- Reading map files
- Validating syntax
- Creating hubs and connections
- Detecting invalid configurations
- Building the internal graph representation

### Graph

Stores:

- Hubs
- Connections
- Capacities
- Zone types
- Coordinates

The graph is transformed into a flow network used by the routing algorithm.

### Flow Graph

A time-expanded residual network used to model:

- Time progression
- Hub capacities
- Connection capacities
- Waiting actions
- Multi-turn movements

### Solver

Computes the optimal drone schedule using a maximum flow approach.

---

## Algorithm

### Graph Transformation

The original graph is transformed into a time-expanded network.

Each hub is duplicated for every simulation turn:

```text
Hub A at turn 0
Hub A at turn 1
Hub A at turn 2
...
```

To enforce hub capacities, every node is split into:

```text
(A, t, IN)
(A, t, OUT)
```

and connected using:

```text
(A,t,IN) -> (A,t,OUT)
```

with capacity equal to the hub capacity.

### Hub Capacity Control

Hub occupancy limits are enforced through node splitting.

For example:

```text
(A,t,IN)
     |
     | capacity = max_drones
     |
(A,t,OUT)
```

This ensures that no more drones than allowed may occupy the hub during a turn.

### Connection Capacity Control

Connections are represented as:

```text
(A,t,OUT)
     |
     | connection capacity
     |
(B,t+cost,IN)
```

This guarantees that connection limits are respected.

### Restricted Zones

Restricted zones require two turns to enter.

Example:

```text
(A,t,OUT)
        |
        |
        v
(B,t+2,IN)
```

The drone remains in transit during the intermediate turn.

### Priority Zones

Priority zones do not reduce travel cost.

Instead, they are preferred during pathfinding.

When exploring neighbors in the residual graph, priority edges are processed before normal ones.

### Maximum Flow

The routing problem is solved using a residual network and an Edmonds-Karp style algorithm:

1. Build the time-expanded graph.
2. Perform BFS to find an augmenting path.
3. Compute the bottleneck capacity.
4. Push flow through the path.
5. Repeat until no augmenting path exists.

### Incremental Expansion

The time-expanded network is grown progressively.

Instead of rebuilding the entire network for each turn count:

```text
T = 1
T = 2
T = 3
...
```

the solver only extends the existing network with newly required time layers.

This significantly reduces overall computation time.

---

## Complexity

### Flow Graph Construction

The time-expanded graph contains:

```text
O(H × T)
```

nodes, where:

- H = number of hubs
- T = number of simulated turns

### Edmonds-Karp

Find the shortest available path (BFS).\
Calculate the maximum flow along that path.\
Update the time-expanded graph.

Maximum flow complexity:

```text
O(V × E²)
```

where:

- V = number of temporal nodes
- E = number of temporal edges

### Path Search

Each augmenting path is found using BFS (Breadth-First Search). This algorithm guarantees finding the path between origin and destination in the fewest number of hops:

```text
O(V + E)
```

---

## Visual Representation

The simulation output is displayed in the terminal.

Features include:

- Colored hubs
- Bold formatting for restricted zones
- Italic formatting for priority zones
- Turn-by-turn drone movement visualization

Example:

```text
D1-waypoint1 D2-junction
D1-goal D2-goal
```

Legend:

- **Bold** → Restricted zone
- *Italic* → Priority zone

---

## Installation

Create a virtual environment and install all project dependencies:

```bash
make install
```

---

## Usage

Run the simulation:

```bash
make run MAP=<map path>
```

Debug mode:

```bash
make debug MAP=<map path>
```

---

## Static Analysis

Mandatory project checks:

```bash
make lint
```

Strict checks:

```bash
make lint-strict
```

---

## Cleaning

Remove caches:

```bash
make clean
```

Remove caches and the virtual environment:

```bash
make fclean
```

Rebuild the environment from scratch:

```bash
make re
```

---

## Example Input

```text
nb_drones: 2

start_hub: start 0 0 [color=green]

hub: waypoint1 1 0
hub: waypoint2 2 0

end_hub: goal 3 0 [color=red]

connection: start-waypoint1
connection: waypoint1-waypoint2
connection: waypoint2-goal
```

---

## Example Output

```text
D1-waypoint1

D1-waypoint2 D2-waypoint1

D1-goal D2-waypoint2

D2-goal
```

---

## Resources

### Graph Theory

- Edmonds-Karp Algorithm
- Residual Networks
- Maximum Flow Problems
- Time-Expanded Networks

### Python Documentation

- collections.deque
- collections.defaultdict
- typing
- regex

### AI Usage

AI tools were used as a learning and productivity aid for:

- Algorithm discussion
- Documentation review
- Documentation generation
- Flow network modelling
- README drafting
- Code review and optimization suggestions

All generated content was reviewed, tested and adapted before being integrated into the final implementation.