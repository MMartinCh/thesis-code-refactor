from enum import Enum

class Condition(Enum):
    CONGRUENT = "Congruent"
    INCONGRUENT_REAL = "Incongruent_Real"
    INCONGRUENT_FAKE = "Incongruent_Fake"
    NEUTRAL = "Neutral"
    TARGET = "Target"