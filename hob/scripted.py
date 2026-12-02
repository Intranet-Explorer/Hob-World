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
        held = set(w.hands)
        evening = w.hour >= 18 or w.hour < 5
        carried = w.carrying_roots()

        if w.roots["cooked"] and w.hunger <= 60:
            return ("eat", "cooked root")
        if w.roots["raw"] and w.hunger <= 12 and not w.lit and w.firewood == 0:
            return ("eat", "raw root")                       # nothing to cook with: better than starving

        if w.firewood < 6 and w.logs > 0 and not w.lit:      # the night's wood is cut before the fire is lit
            if "axe" not in held:
                if w.free_hands() <= 0:
                    return self.set_down(w, keep="axe")
                return ("take", "axe")
            return ("chop", "log")
        if "axe" in held:
            return ("put", "axe")

        if w.t + 600 > w.watered_until:                      # water once a day, well before the soil dries
            if "watering can" not in held:
                if w.free_hands() <= 0:
                    return self.set_down(w, keep="watering can")
                return ("take", "watering can")
            return ("water", "root bed") if w.can_full else ("fill", "watering can")
        if "watering can" in held:
            return ("put", "watering can")

        if evening and not w.lit and w.firewood > 0:
            return ("light", "full fire" if w.firewood > 3 else "small fire")
        batch = min(3 if w.pot_ready() else 1, 4 if "basket" in held else 1)
        if w.roots["raw"] and w.lit and (w.roots["raw"] >= batch or w.ripe == 0 or w.root_room() <= 0):
            return ("cook", "raw root")
        if not w.roots["cooked"] and w.roots["raw"] < batch and w.ripe > 0 and w.root_room() > 0:
            return ("dig", "root")                           # always working toward cooked food in hand

        if w.rest <= 45 and (w.night or w.rest <= 15):
            return ("sleep", "bed")
        return None

    def set_down(self, w, keep):
        for item in w.hands:
            if item not in (keep, "basket"):
                return ("put", item)
        return None


class Toolmaker(Steady):
    name = "toolmaker"

    def choose(self, w):
        held = set(w.hands)
        if w.hunger > 45 and w.rest > 45 and not w.night and len(w.made) < 3:
            if "basket" not in w.made:
                if "broken basket" not in held:
                    return ("take", "broken basket")
                return ("join", "broken basket and string") if "string" in held else ("take", "string")
            if "clay pot" not in w.made:
                return ("shape", "clay") if "clay" in held else ("take", "clay")
            if "sharp stick" not in w.made and "clay pot" not in held:   # two hands: the pot goes to the stove first
                return ("shape", "stick") if "stick" in held else ("take", "stick")
        if "clay pot" in held and w.at == "stove":
            return ("put", "clay pot")                       # the pot lives by the stove from its first use
        return super().choose(w)

    def set_down(self, w, keep):
        for item in w.hands:
            if item not in (keep, "basket", "sharp stick", "clay pot"):
                return ("put", item)
        return ("put", "sharp stick") if "sharp stick" in w.hands else None
