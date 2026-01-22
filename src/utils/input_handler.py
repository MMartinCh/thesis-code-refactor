from psychopy import core, event
from enum import Enum

class Input(Enum):
    RESPONSE = "response"
    TRIGGER = "trigger"
    QUIT = "quit"

def handle_input(keys: list[str]) -> str:
    if "1" in keys:
        return Input.RESPONSE
    
    if "q" in keys:
        return Input.QUIT
    
    if "t" in keys:
        return Input.TRIGGER
        


    