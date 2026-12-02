"""Hobs with no mind, for checking the world before a model is attached (M1).

Idle does nothing at all. Steady follows the food chain without a wasted step and never makes a tool.
Toolmaker is Steady after a morning at the bench. If Idle does not die, the world has no teeth. If Steady has
no time left over, the world cannot be won. If Toolmaker is no better off than Steady, making things is pointless.
"""


class Idle:
    name = "idle"

    def choose(self, w):
        return None


class Steady:
    name = "steady"

    def choose(self, w):
        evening = w.hour >= 18 or w.hour < 5

        if w.shelf["cooked"] and w.hunger <= 60:
            return ("eat", "cooked root")
        if w.raw() and w.hunger <= 12 and not w.lit and w.firewood == 0:
            return ("eat", "raw root")                       # nothing to cook with: better than starving

        if w.free_hands() <= 0 and w.hands:                  # scrap in both hands gets in the way of every chore
            return ("put", w.hands[0])
        if w.firewood < 6 and w.logs > 0 and not w.lit and w.free_hands() > 0:
            return ("chop", "log")                           # the night's wood is cut before the fire is lit
        if w.t + 600 > w.watered_until and w.free_hands() > 0:
            return ("water", "root bed")                     # once a day, well before the soil dries

        if evening and not w.lit and w.firewood > 0:
            return ("light", "full fire" if w.firewood > 3 else "small fire")
        batch = min(3 if w.has("clay pot") else 1, 4 if w.has("basket") else 1)
        if w.raw() and w.lit and (w.raw() >= batch or w.ripe == 0 or w.root_room() <= 0):
            return ("cook", "raw root")
        if not w.shelf["cooked"] and w.raw() < batch and w.ripe > 0 and w.root_room() > 0 and w.free_hands() > 0:
            return ("dig", "root")                           # always working toward cooked food on the shelf
        if w.carried and w.root_room() <= 0 and not w.lit:
            return ("put", "raw roots")                      # full hands and a cold stove: shelve them

        if w.rest <= 45 and (w.night or w.rest <= 15):
            return ("sleep", "bed")
        return None


class Toolmaker(Steady):
    name = "toolmaker"

    def choose(self, w):
        held = set(w.hands)
        if w.hunger > 45 and w.rest > 45 and not w.night and len(w.made) < 3 and not w.carried:
            if not w.has("basket"):
                if "broken basket" not in held:
                    return ("take", "broken basket")
                return ("join", "broken basket and string") if "string" in held else ("take", "string")
            if not w.has("clay pot"):
                return ("shape", "clay") if "clay" in held else ("take", "clay")
            return ("shape", "stick") if "stick" in held else ("take", "stick")
        return super().choose(w)
