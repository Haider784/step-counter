class StepCounter:
    def __init__(self):
        self.steps = 0
        self.calories_per_step = 0.04  # Average estimate
        self.meters_per_step = 0.76    # Average stride length in meters

    def add_step(self):
        self.steps += 1

    def reset(self):
        self.steps = 0

    def get_steps(self):
        return self.steps

    def get_calories(self):
        return self.steps * self.calories_per_step

    def get_distance(self):
        return self.steps * self.meters_per_step
