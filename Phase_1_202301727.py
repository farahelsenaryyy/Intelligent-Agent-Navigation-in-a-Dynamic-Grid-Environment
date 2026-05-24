# PHASE 1: REACTIVE NAVIGATION

import random
# 'random' is used to generate dynamic environments (position of an agent goal).
import copy
# 'copy' allows creating copies of the environment for fair comparison between modes.

# ENVIRONMENT CLASS
class Environment:
    # Initialize the environment with a fixed grid size
    # then generate a random layout of goal.
    def __init__(self, size=5):
        self.size = size
        self.goal = None
        self.generate_world()

    # Return a random empty cell that is not already occupied
    # ensuring no overlap between agent or goal.
    def get_empty_cell(self, used):
        while True:
            r = random.randint(0, self.size - 1)
            c = random.randint(0, self.size - 1)
            if (r, c) not in used:
                return (r, c)
    
    # Create the world layout starting with the goal position
    # tracking used cells to prevent overlap with future elements.
    def generate_world(self):
        used = set()
        self.goal = self.get_empty_cell(used)
        used.add(self.goal)

    # Render the grid in a simple visual form
    # allowing us to track the agent and goal at each step.
    def display(self, agent_pos):
        for r in range(self.size):
            for c in range(self.size):
                cell = (r, c)
                if cell == agent_pos:
                    print("A", end=" ") #Agent symbol in the grid
                elif cell == self.goal:
                    print("G", end=" ") #Goal symbol in the grid
                else:
                    print(".", end=" ") #Free Space (Null) symbol in the grid
            print()
        print()


# AGENT CLASS
class Agent:
    # Initialize the agent with its environment, starting position, and movement mode
    # defining how it will interact with the grid.
    def __init__(self, env, start_pos, mode="bouncy"):
        self.env = env
        self.pos = start_pos
        self.mode = mode

        # Define a fixed movement cycle (NESW) and a pointer to track the current direction
        # enabling deterministic navigation behavior as required in the Research project.
        self.moves = ["north", "east", "south", "west"]
        self.index = 0

        # Track agent performance metrics (steps and rewards)
        # useful for evaluating efficiency across different modes.
        self.steps_taken = 0

    # work out the next position based on the chosen direction
    # separating movement logic for clarity and reuse.
    def next_position(self, direction):
        r, c = self.pos
        if direction == "north":
            return r - 1, c
        elif direction == "south":
            return r + 1, c
        elif direction == "east":
            return r, c + 1
        elif direction == "west":
            return r, c - 1
        
    # Execute one movement step by selecting the next direction in the cycle
    # then computing and reporting the intended move for traceability.
    def move(self):
        direction = self.moves[self.index]
        
        print(f" Current position: {self.pos}")
        print(f" Trying to move: {direction}")

        # Step 1: compute next position
        nr, nc = self.next_position(direction)

        # Step 2: Handle boundary using "bouncy" logic:
        # if the move goes outside the boundary, the agent stays in place and fails to move
        if self.mode == "bouncy":
            if nr < 0 or nr >= self.env.size or nc < 0 or nc >= self.env.size:
                print(" Move failed because the agent hit boundary (Bouncy)")
                self.index = (self.index + 2) % 4  
                return False

        # Handle boundary using "wrap-around" logic:
        # positions that go outside the boundary are mapped to the opposite side of the grid.
        elif self.mode == "wrap":
            nr = nr % self.env.size
            nc = nc % self.env.size 

        # Step 3: Apply the move and update the agent’s state
        # tracking progress by incrementing the step counter.
        self.pos = (nr, nc)
        self.steps_taken += 1
        print(f" Move successful, New position is: {self.pos}")

        # Step 4: Check goal condition:
        # reaching the goal ends the episode successfully.
        if self.pos == self.env.goal:
            print(" GOAL REACHED!")
            return True

        # Step 5: Move to the next direction in the cycle
        # continuing exploration when no terminal condition is met.
        self.index = (self.index + 1) % 4
        return False


# RUNNING THE CODE 
# Run a single simulation episode under a given mode
# initializing the setup and clearly labeling the experiment.
def run_simulation(env, start_pos, mode="bouncy", max_steps=15):
    print(f"\n || Phase 1 | Mode: {mode.upper()} ||\n")

    # Create an independent copy of the environment to ensure fair testing
    # then initialize the agent with the same starting conditions.
    env_copy = copy.deepcopy(env)
    agent = Agent(env_copy, start_pos, mode)

    # Iterate through the simulation steps
    # displaying the environment at each step to track the agent’s progress.
    for step in range(max_steps):
        print(f"Step {step + 1}")
        env_copy.display(agent.pos)

        # check if the goal has been reached.
        reached_goal = agent.move()

        # If the goal is reached, terminate the episode early
        # and return the performance metrics for evaluation.
        if reached_goal:
            print(f"\n Finished in {step + 1} steps")
            return {
                "mode": mode,
                "reached_goal": True,
                "steps": step + 1
            }

    # If the goal is not reached within the step limit
    # return final metrics to reflect unsuccessful navigation.
    print("\n Goal not reached")
    return {
        "mode": mode,
        "reached_goal": False,
        "steps": max_steps
    }


# COMPARING THE BOUNCY AND WRAP AROUND MODES
# Set up a single shared environment and starting point
# ensuring both modes are tested under identical conditions.
def compare_modes(size=5, max_steps=15):
    env = Environment(size=size)
    used = set([env.goal])
    start_pos = env.get_empty_cell(used)

    # Display the shared setup details
    # making the comparison transparent and easy to verify.
    print("|| SAME WORLD FOR BOTH MODES ||")
    print(f"Start Position: {start_pos}")
    print(f"Goal: {env.goal}")

    # Run both navigation modes on the same setup
    # enabling a fair comparison of their behavior and performance.
    result_bouncy = run_simulation(env, start_pos, mode="bouncy", max_steps=max_steps)
    result_wrap = run_simulation(env, start_pos, mode="wrap", max_steps=max_steps)

    # Present the outcomes for both modes
    # allowing direct inspection before analysis.
    print("\n|| FINAL COMPARISON ||")
    print(result_bouncy)
    print(result_wrap)

    print("\n|| ANALYSIS ||")

    # Compare efficiency when both modes succeed
    # using step count as a simple performance metric.
    if result_bouncy["reached_goal"] and result_wrap["reached_goal"]:
        if result_bouncy["steps"] < result_wrap["steps"]:
            print(" Bouncy is more efficient")
        elif result_wrap["steps"] < result_bouncy["steps"]:
            print(" Wrap is more efficient")
        else:
            print(" Both have same efficiency")

    # Handle partial success:
    # highlight when only the bouncy mode is able to reach the goal.
    elif result_bouncy["reached_goal"]:
        print(" Only Bouncy reached the goal")

    # Handle partial success:
    # highlight when only the wrap mode is able to reach the goal.
    elif result_wrap["reached_goal"]:
        print(" Only Wrap reached the goal")
    
    # Handle failure case:
    # indicate that neither mode was able to reach the goal.
    else:
        print(" Neither reached the goal")

# Entry point of the program:
# runs the experiment and triggers the full comparison between both modes.
if __name__ == "__main__":
    compare_modes(size=5, max_steps=15)