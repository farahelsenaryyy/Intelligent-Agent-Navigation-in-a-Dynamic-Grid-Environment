# PHASE 2: Object Interaction and Planning 

import random    # Used for random positions and movement choices


# ENVIRONMENT CLASS
class Environment:
    def __init__(self, rows=6, cols=4):
        # Initialize grid size
        self.rows = rows
        self.cols = cols

        self.walls = set()      # Fixed obstacles
        self.movable = set()    # Movable obstacles
        self.goal = None        # Target cell

        self.generate_world()   # Build the world layout

    def get_empty_cell(self, used):
        while True:
            # Generate a random cell within grid boundaries
            cell = (random.randint(0, self.rows - 1),
                    random.randint(0, self.cols - 1))
             # Return only if the cell is not already occupied
            if cell not in used:
                return cell

    def generate_world(self):
        used = set()    # Track occupied cells to avoid overlapping

        # Goal
        self.goal = self.get_empty_cell(used)   # Place goal in a free cell
        used.add(self.goal)                     # Mark goal as occupied

        # Walls
        for _ in range(random.randint(3, 4)):   
            cell = self.get_empty_cell(used)    # Pick a free cell for a wall
            self.walls.add(cell)                # Add as fixed obstacle
            used.add(cell)                      # Mark cell as occupied

        # Movable obstacles
        for _ in range(random.randint(2, 3)):
            cell = self.get_empty_cell(used)     # Pick a free cell for movable object
            self.movable.add(cell)               # Add as movable obstacle
            used.add(cell)                       # Mark cell as occupied

    def display(self, agent_pos):
        # Loop through each cell in the grid
        for r in range(self.rows):
            for c in range(self.cols):

                if (r, c) == agent_pos:
                    print("A", end=" ") # Agent position
                elif (r, c) == self.goal:
                    print("G", end=" ") # Goal cell
                elif (r, c) in self.walls:
                    print("W", end=" ") # Fixed obstacle (Wall)
                elif (r, c) in self.movable:
                    print("M", end=" ") # Movable obstacle
                else:
                    print(".", end=" ") # Empty space
            print() # Move to next row
        print() # Add spacing after grid


# AGENT CLASS
class Agent:
    def __init__(self, env):
        self.env = env
        self.pos = self.get_start() # Start the agent at a valid start position
        self.visited = set()        # Store visited cells to avoid loops
        self.failed_moves = set()   # Track blocked moves to improve decisions

    def get_start(self):
        while True:
            # choose a random position in the grid
            pos = (random.randint(0, self.env.rows - 1),
                   random.randint(0, self.env.cols - 1))
            # make sure that start is not blocked or on the goal
            if (pos not in self.env.walls and
                pos not in self.env.movable and
                pos != self.env.goal):
                return pos  # Valid start position

    # BOUNCY MOVEMENT
    def get_neighbors(self):
        r, c = self.pos # Current agent position

        moves = {
            "NORTH": (r - 1, c),
            "SOUTH": (r + 1, c),
            "WEST": (r, c - 1),
            "EAST": (r, c + 1)
        }   # Possible moves with resulting positions

        valid = {}  # Store only valid or allowed moves

        for move, (nr, nc) in moves.items():
             # Apply "bouncy" boundaries (stay inside grid)
            if nr < 0: nr = 0
            if nr >= self.env.rows: nr = self.env.rows - 1
            if nc < 0: nc = 0
            if nc >= self.env.cols: nc = self.env.cols - 1

            valid[move] = (nr, nc)   # Save modified valid move

        return valid    # Return all valid neighbor positions
    
    # PUSH MOVABLE OBSTACLE
    def push_obstacle(self, next_pos):
        r, c = next_pos
        # Direction of movement (from agent to obstacle)
        dr = r - self.pos[0]
        dc = c - self.pos[1]

        push_pos = (r + dr, c + dc) # Target position after pushing

        # Check if pushing stays inside grid and target cell is free
        if (0 <= push_pos[0] < self.env.rows and
            0 <= push_pos[1] < self.env.cols and
            push_pos not in self.env.walls and
            push_pos not in self.env.movable and
            push_pos != self.env.goal):

            # Push is valid so we update movable obstacle position
            self.env.movable.remove(next_pos)
            self.env.movable.add(push_pos)

            print(f" Obstacle pushed from {next_pos} to {push_pos}")  # Successful push
            return True

        print(" Cannot push obstacle (blocked)")    # Push failed
        return False

    # DECISION MAKING
    def choose_move(self):
        neighbors = self.get_neighbors()    # Get possible next positions

        best = []   # Preferred moves (unvisited & safe)
        fallback = []   # Alternative moves if no best option

        for move, pos in neighbors.items():

            # Skip moves that already failed before
            if move in self.failed_moves:
                continue

            # Priority 1: move directly to goal if found
            if pos == self.env.goal:
                print(" Goal detected nearby!")
                return move, pos

            # Priority 2: prefer new (unvisited) cells
            if pos not in self.visited:
                best.append((move, pos))

            fallback.append((move, pos))    # Keep as backup option

        if best:
            print(" Choosing UNVISITED cell (memory-based)")
            return random.choice(best)  # Prefer exploring new cells

        if fallback:
            print(" Using fallback move")
            return random.choice(fallback)  # No new cells so we reuse options

        # Reset memory if all moves are blocked
        print(" Resetting failed moves....")
        self.failed_moves.clear()
        return random.choice(list(neighbors.items()))   # Try any move again

    # MOVE FUNCTION
    def move(self):
        print(f" Current position of agent: {self.pos}") # Show agent location

        move, next_pos = self.choose_move() # Decide next action

        print(f" Trying to move to : {move}")   # Display chosen move

        #  BOUNCY FAIL
        if next_pos == self.pos:
            print(" Move failed (bouncy boundary || no movement)")   # Hit boundary so no change
            self.failed_moves.add(move) # Remember failed move
            return

        #  WALL
        if next_pos in self.env.walls:
            print(" Hit WALL so move will blocked")   # Collision with fixed obstacle
            self.failed_moves.add(move)         # Store as a failed move
            return

        #  MOVABLE Obstacle Handling
        if next_pos in self.env.movable:
            print(" Movable obstacle detected!")

            pushed = self.push_obstacle(next_pos)  # Attempt to push obstacle
            if not pushed:
                print(" Move failed (cannot push obstacle)")    # Push blocked
                self.failed_moves.add(move) # Record the failed move
                return

        # Move succeeded so we update agent state
        self.pos = next_pos
        self.visited.add(self.pos)  # Track visited cell

        # Reset failed moves after a successful step
        self.failed_moves.clear()

        print(f" Move successful , New position: {self.pos}")   # Show new location
        print(f" Visited cells: {self.visited}")    # Display memory


# RUN 
def run():
    env = Environment()
    agent = Agent(env)

    summary = []

    # Display initial setup of the environment
    print("|| INITIAL STATE ||")
    print(f"Start Position: {agent.pos}")   # Agent start location
    print(f"Goal: {env.goal}")              # Goal cell
    print(f"Walls: {list(env.walls)}")      # Fixed obstacles
    print(f"Movable Obstacles: {list(env.movable)}")    # Pushable objects
    print("||||||||||||||||||||||||||||||||||||||||||\n")

    for step in range(50):
        print(f"|| Step {step+1} ||")   # Current simulation step
        env.display(agent.pos)          # Show grid state

        goal_reached = (agent.pos == env.goal)

        summary.append({
        "Steps": step + 1,
        "Goal Reached": goal_reached
        })

        if goal_reached:
            print(" GOAL REACHED! Agent stops.")     # Stop when goal reached
            break

        agent.move()    # Run one move

    # PRINTING TABLE
    print("\n ||| Summary ||||||||||||||||||||||")
    print(f" {'Steps':>5} | {'Goal Reached':>12}")
    print("-"*35)

    for row in summary:
        print(f" {row['Steps']:>5} | {'Yes' if row['Goal Reached'] else 'No':>12}")


run()