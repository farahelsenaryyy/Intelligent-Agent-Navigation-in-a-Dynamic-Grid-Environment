# PHASE 3: PERCEPTION, HIERARCHY, LEARNING

import random   # Random choices for agent movement
import numpy as np  # Numerical operations 
import matplotlib.pyplot as plt # Plotting results and visualizing performance

 
# ENVIRONMENT CLASS
class Environment:
    def __init__(self, rows=6, cols=4):
 
        # Define grid size
        self.rows = rows
        self.cols = cols
 
        # Store environment elements
        self.obstacles = [] # fixed blocks (Wall)
        self.food = []  # reward points (food)
        self.goal = None    # target position (Goal)

        # Initialize world layout
        self.generate_world()

    def get_empty_cell(self, used):
 
        # Keep searching until we find a free cell
        while True:
            r = random.randint(0, self.rows - 1)
            c = random.randint(0, self.cols - 1)

            # Return position only if it's not already used by another element
            if (r, c) not in used:
                return (r, c)

    def generate_world(self):   
        used = []   # Track occupied cells to avoid overlap

        # Place goal in a free position
        self.goal = self.get_empty_cell(used)
        used.append(self.goal)

        # Randomly place a few obstacles (3–4 obstacles , each time randomly)
        for _ in range(random.randint(3, 4)):
            obs = self.get_empty_cell(used)
            self.obstacles.append(obs)  # add obstacle
            used.append(obs)    # mark cell as occupied

        # Randomly place some food items (1–3 rewards , each time randomly)
        for _ in range(random.randint(1, 3)):
            f = self.get_empty_cell(used)
            self.food.append(f) # add food
            used.append(f)  # mark cell as occupied

    def display(self, agent_pos):
 
        # Print the grid with all the elements
        for r in range(self.rows):
            for c in range(self.cols):

                # Show agent position
                if (r, c) == agent_pos:
                    print("A", end=" ")

                # Show goal
                elif (r, c) == self.goal:
                    print("G", end=" ")

                # Show obstacles (walls)
                elif (r, c) in self.obstacles:
                    print("W", end=" ")

                # Show food (reward points)
                elif (r, c) in self.food:
                    print("$", end=" ")

                # Empty cell
                else:
                    print(".", end=" ")
            
            print() # new row 
        print() # spacing after grid


# AGENT CLASS
class Agent:
    def __init__(self, env):
 
        # Link agent to the environment
        self.env = env

        # Start at a free position (avoid overlapping with obstacles, food, and goal)
        self.pos = env.get_empty_cell(env.obstacles + env.food + [env.goal])
        
        # Initialize agent state
        self.energy = 15    # Initialize agent energy
        self.steps = 0  # Initialize agent steps taken by 0

    def sense(self):
 
        # Get current position
        r, c = self.pos

        # Define possible moves around the agent
        directions = {
            "north": (r - 1, c),
            "south": (r + 1, c),
            "west": (r, c - 1),
            "east": (r, c + 1)
        }

        # Store what the agent detects around it
        perception = {}

        # Check each direction and label what exists there
        for d, (nr, nc) in directions.items():

            # Out of bounds so agent treats it as a wall (bouncy boundaries)
            if nr < 0 or nr >= self.env.rows or nc < 0 or nc >= self.env.cols:
                perception[d] = "wall"

            # Obstacle detected
            elif (nr, nc) in self.env.obstacles:
                perception[d] = "obstacle"

            # Goal detected
            elif (nr, nc) == self.env.goal:
                perception[d] = "goal"
            
            # Food detected
            elif (nr, nc) in self.env.food:
                perception[d] = "food"

            # empty space
            else:
                perception[d] = "empty"

        # Return the full perception list
        return perception

    def decide(self, perception):
 
        # PRIORITY 1: move directly toward the goal if near
        for d, obj in perception.items():
            if obj == "goal":
                return d, "Moving toward GOAL!!!!!"
            
        # PRIORITY 2: move toward food to regain energy (+3)
        for d, obj in perception.items():
            if obj == "food":
                return d, "Moving toward FOOD!!!!! "

        # PRIORITY 3: explore any safe (empty) direction
        safe_moves = [d for d, obj in perception.items() if obj == "empty"]

        # Choose a random safe move if available
        if safe_moves:
            move = random.choice(safe_moves)
            return move, "Random safe exploration"

        # PRIORITY 4: fallback to any direction if no there is no safe option
        move = random.choice(list(perception.keys()))
        return move, "No safe moves.. choosing a random fallback"

    def move(self, direction):
 
        # Current position
        r, c = self.pos

        # Map directions to new positions
        moves = {
            "north": (r - 1, c),
            "south": (r + 1, c),
            "west": (r, c - 1),
            "east": (r, c + 1)
        }

        # Get next position based on chosen direction
        nr, nc = moves[direction]

        # Check boundary limits before moving
        if nr < 0 or nr >= self.env.rows or nc < 0 or nc >= self.env.cols:
            print(f"Move {direction} FAILED! because its at the edge")
            return False

        # Block move if an obstacle is in the way
        if (nr, nc) in self.env.obstacles:
            print(f"Move {direction} FAILED! because there is an obstacle")
            return False

        # Update position and agent state
        self.pos = (nr, nc)
        self.energy -= 1    # consuming energy per move
        self.steps += 1     # add total steps

        # Log successful moves and updated status
        print(f"Move {direction} SUCCESS!!")
        print(f" Step {self.steps} || Energy left = {self.energy}")

        # Check if agent found the food
        if self.pos in self.env.food:
            self.env.food.remove(self.pos)  # consume food and remove it from the grid
            self.energy += 3    # gain energy (+3)

            # Log energy update after eating
            print(" Ate food.. gained energy (+3)")
            print(f" Step {self.steps} || Energy after eating = {self.energy}")
        
        # Move completed successfully
        return True

# RUNNING THE EPISODES
def run():

    # Number of simulation runs
    episodes = 3

    # Store results for analysis
    results = []

    # Run multiple episodes to evaluate the performance
    for ep in range(1, episodes + 1):
        print(f"\n|||||| EPISODE {ep} ||||||")

        # Create new environment and agent for each episode
        env = Environment()
        agent = Agent(env)

        # Run simulation until goal is reached or energy runs out
        while True:
            env.display(agent.pos)

            # Check goal condition
            if agent.pos == env.goal:
                print(" GOAL REACHED!!!")
                break

            # Check energy conditiom
            if agent.energy <= 0:
                print(" Energy finished!!!")
                break

            # Sense environment around the agent 
            perception = agent.sense()
            print("Perception:", perception)

            # Decide next move based on the perception
            direction, reason = agent.decide(perception)
            print("Decision:", direction, "|", reason)

            # Execute chosen action
            agent.move(direction)

        # Record episode outcome
        success = 1 if agent.pos == env.goal else 0

        # Save results: episode, steps, remaining energy, success flag (1 or 0)
        results.append([ep, agent.steps, agent.energy, success])

        # Print final performance summary
        print(f"Steps: {agent.steps}, Energy left: {agent.energy}")

    # Display the results table
    print("\n|||||| RESULTS TABLE ||||||")
    print("Episode | Steps | Energy | Goal reached")

    # Print each episode result in table format
    for r in results:
        print(f"{r[0]:<7} | {r[1]:<5} | {r[2]:<6} | {r[3]}")

    # Convert results into structured summary (for analysis/plotting)
    summary = []
    for r in results:
        summary.append({
            "Episode": r[0],
            "Steps": r[1],
            "Energy Left": r[2],
            "Goal Reached": r[3]
        })

    # Extract data for plotting
    episodes_list = [row['Episode'] for row in summary]
    steps_list = [row['Steps'] for row in summary]
    energy_list = [row['Energy Left'] for row in summary]
    goal_list = [row['Goal Reached'] for row in summary]

    # Create figure with two subplots
    fig, axs = plt.subplots(2, 1, figsize=(10, 10))

    # Prepare table data (format success as Yes/No)
    table_data = [[row['Episode'], row['Steps'], row['Energy Left'],
                   "Yes" if row['Goal Reached'] else "No"] for row in summary]

    # Hide axis to display table only
    axs[0].axis('off')

    # Create table inside the first subplot
    table = axs[0].table(
        cellText=table_data,
        colLabels=["Episode", "Steps", "Energy Left", "Goal Reached"],
        cellLoc='center', 
        loc='center')
    
    # Adjust table appearance
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.5)

    # Add title to the table
    axs[0].set_title("comparison of the Episodes", fontsize=14)

    # Set bar positions and width
    x = np.arange(len(episodes_list))
    width = 0.3

    # Plot steps and energy as grouped bars
    axs[1].bar(x - width/2, steps_list, width, label='Steps', color="#B04C81")
    axs[1].bar(x + width/2, energy_list, width, label='Energy Left', color="#228DAE")

    # Forcing the Y axis (Steps) to be integer values
    from matplotlib.ticker import MaxNLocator
    axs[1].yaxis.set_major_locator(MaxNLocator(integer=True))

    # explain each bar group with goal its status
    for i, reached in enumerate(goal_list):
        label = 'Goal' if reached else 'Fail'
        axs[1].text(i,
                    max(steps_list[i], energy_list[i]) + 0.5, # position above bars
                    label,
                    ha='center',
                    fontsize=9,
                    fontweight='bold')

    # arrange axes labels and title
    axs[1].set_xticks(x)
    axs[1].set_xticklabels(episodes_list)
    axs[1].set_ylabel("Steps")
    axs[1].set_xlabel("Episode")
    axs[1].set_title("Steps vs Energy per Episode")

    # Show legend for explanation
    axs[1].legend()

    # Add grid for better readability
    axs[1].grid(axis='y', linestyle='--', alpha=0.6)

    # Adjust layout to prevent overlap
    plt.tight_layout()

    # Display the final visualization
    plt.show()

# Run the simulation
run()