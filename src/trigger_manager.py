from .utils.input_handler import *
from psychopy import core, event, parallel

class TriggerManager:
    def __init__(
        self,
        testing: bool = True,
        trigger_pin: int = 10,
        n_reads: int = 10,
        sleep_after_read: float = 0.002,
        ):

        self.testing = testing
        self.trigger_pin = trigger_pin
        self.n_reads = n_reads
        self.sleep_after_read = sleep_after_read

        self.triggers_received = 0
        self.first_trigger_received = False
        self.exp_clock = None

        self._last_state = 0

    def receive_trigger(self):
        if self.testing:
            core.wait(1)
            return
            # while True:
            #     if handle_input(event.getKeys()) == Input.TRIGGER:
            #         print(f"Trigger received by button press.")
            #         return
        
        triggered = False
        self._last_state = 0 
        while not triggered:
            rep = 0
            pulse_detected = False

            while rep < self.n_reads:
                if parallel.readPin(self.trigger_pin) == 1:
                    pulse_detected = True
                core.wait(self.sleep_after_read)
                rep += 1

            current_state = 1 if pulse_detected else 0

            if current_state == 1 and self._last_state == 0:
                triggered = True
                self.triggers_received += 1
                print(f"REAL TRIGGER: {self.triggers_received}")

            self._last_state = current_state

    def start_exp_clock(self):
        self.exp_clock = core.Clock()
        self.first_trigger_received = True
        print("First Trigger Received. Experiment Clock started.")

    def wait_for_triggers(self, ticks_to_wait: int = 2) -> bool:
        for _ in range(ticks_to_wait):
            self.receive_trigger()

            if not self.first_trigger_received:
                self.start_exp_clock()

        self.triggers_received = 0
        print(f"Triggers awaited at Time: {self.exp_clock.getTime(): 3f}")
        return True
    
    def timestamp(self):
        if self.exp_clock:
            return self.exp_clock.getTime()
        
# Test
if __name__ == "__main__":
    trigger_manager = TriggerManager()

    for _ in range(3):
        trigger_manager.wait_for_triggers(3)