class PetStats:
    def __init__(self, character):
        self.character = character

        self.hunger = 80.0
        self.mood = 90.0
        self.energy = 100.0
        self.affection = 0.0

        if character == "bubu":
            self.hunger_rate = 0.18
            self.energy_rate = 0.10
            self.patience = 7
        else:
            self.hunger_rate = 0.12
            self.energy_rate = 0.16
            self.patience = 5

    def clamp(self, value):
        return max(0, min(100, value))

    def update(self, dt, state):
        self.hunger -= self.hunger_rate * dt

        if state == "sleep":
            self.energy += 3 * dt
        elif state == "walk":
            self.energy -= self.energy_rate * 2 * dt
        else:
            self.energy -= self.energy_rate * dt

        if self.hunger < 30:
            self.mood -= 0.2 * dt

        self.hunger = self.clamp(self.hunger)
        self.energy = self.clamp(self.energy)
        self.mood = self.clamp(self.mood)

    def feed(self):
        self.hunger = self.clamp(self.hunger + 25)
        self.mood = self.clamp(self.mood + 10)
        self.affection = self.clamp(self.affection + 2)

    def pet(self):
        self.mood = self.clamp(self.mood + 5)
        self.affection = self.clamp(self.affection + 1)

    def annoy(self):
        self.mood = self.clamp(self.mood - 15)

    def snapshot(self):
        return {
            "Hunger": int(self.hunger),
            "Mood": int(self.mood),
            "Energy": int(self.energy),
            "Affection": int(self.affection)
        }