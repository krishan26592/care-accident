import random
import keyboard
import logging

logger = logging.getLogger(__name__)

class SensorSimulator:
    """
    Simulates accelerometer sensor data.
    """

    def read_accelerometer(self):
        """
        Returns simulated x, y, z accelerometer values.
        """
        x = random.uniform(-0.1, 0.1)
        y = random.uniform(-0.1, 0.1)
        z = random.uniform(9.8, 10.2)
        return {'x': x, 'y': y, 'z': z}

class ImpactDetector:
    """
    Detects impact events, simulated by keyboard input.
    """

    def __init__(self):
        self.impact_detected = False
        keyboard.on_press_key('c', self._on_key_press)

    def _on_key_press(self, event):
        if event.name == 'c':
            self.impact_detected = True
            logger.info("Impact event triggered by key press 'C'")

    def detect_impact(self, accel_data):
        """
        Checks for impact. For simulation, returns True if key was pressed.
        """
        if self.impact_detected:
            self.impact_detected = False  # Reset
            return True
        return False