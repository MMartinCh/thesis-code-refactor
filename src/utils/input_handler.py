from psychopy import core, event
from enum import Enum

class Input(Enum):
    RESPONSE = "response"
    TRIGGER = "trigger"
    QUIT = "quit"

def handle_input(keys: list[str]) -> Input:
    if {"1", "2", "3", "4", "space"} & set(keys):
        print("Response detected")
        return Input.RESPONSE
    
    if "q" in keys:
        return Input.QUIT
    
    if "t" in keys:
        return Input.TRIGGER
        


    