"""
Vehicle Crash Detection and Emergency Alert System
A software-only prototype for demonstration purposes.

Features:
- Simulated accelerometer sensor data
- Impact event detection via keyboard input
- 10-second countdown (Dead Man's Switch)
- IP-based geolocation
- Multi-channel alerting (SMS via free APIs, email, console logs)
- Comprehensive logging
"""

import logging
import threading
import time
from datetime import datetime
from typing import List, Tuple, Optional
import json

try:
    import tkinter as tk
    from tkinter import messagebox
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False
import random
import requests
import keyboard 
from location_module import LocationFetcher
from alert_module import AlertManager
from logger_config import setup_logging
from sensor_module import SensorSimulator, ImpactDetector

# Global logger
logger = logging.getLogger(__name__)


class CrashDetectionSystem:
    """
    Main controller for the Vehicle Crash Detection System.
    Coordinates sensor monitoring, impact detection, and alerting.
    """

    def __init__(self, emergency_contacts: List[str], alert_email: Optional[str] = None):
        """
        Initialize the crash detection system.

        Args:
            emergency_contacts: List of phone numbers for SMS alerts (E.164 format)
            alert_email: Optional email address for alerts
        """
        self.emergency_contacts = emergency_contacts
        self.alert_email = alert_email
        self.sensor = SensorSimulator()
        self.impact_detector = ImpactDetector()
        self.location_fetcher = LocationFetcher()
        self.alert_manager = AlertManager(emergency_contacts, alert_email)
        
        self.is_running = True
        self.impact_detected = False
        self.countdown_active = False
        self.dead_man_switch_duration = 10  # seconds
        
        logger.info("Crash Detection System initialized")

    def sensor_monitoring_loop(self) -> None:
        """
        Continuously monitors sensor data and detects impact events.
        Runs in a separate thread.
        """
        logger.info("Starting sensor monitoring loop")
        
        while self.is_running:
            try:
                # Simulate sensor data acquisition
                accel_data = self.sensor.read_accelerometer()
                print(f"Accelerometer: x={accel_data['x']:.2f}, y={accel_data['y']:.2f}, z={accel_data['z']:.2f}")
                
                # Check for impact
                if self.impact_detector.detect_impact(accel_data):
                    logger.warning("c  IMPACT DETECTED!")
                    self.impact_detected = True
                    self.trigger_emergency_protocol()
                
                # Non-blocking sleep to allow responsive keyboard input
                time.sleep(0.1)
                
            except KeyboardInterrupt:
                logger.info("Sensor monitoring interrupted by user")
                break
            except Exception as e:
                logger.error(f"Error in sensor monitoring: {e}")
                continue

    def trigger_emergency_protocol(self) -> None:
        """
        Initiates the emergency protocol with Dead Man's Switch countdown.
        """
        logger.critical(" EMERGENCY PROTOCOL TRIGGERED")
        
        # Get location
        location = self.location_fetcher.get_location()
        logger.info(f"Current Location: Latitude={location['lat']}, Longitude={location['lon']}")
        
        # Display Are You Okay prompt with countdown
        user_cancelled = self.display_are_you_okay_prompt()
        
        if not user_cancelled:
            # Dead Man's Switch expired - send alerts
            logger.critical(" DEAD MAN'S SWITCH EXPIRED - SENDING EMERGENCY ALERTS")
            self.send_emergency_alerts(location)
        else:
            logger.info(" User confirmed they are okay - Emergency cancelled")

    def display_are_you_okay_prompt(self) -> bool:
        """
        Display a visual countdown prompt asking if the user is okay.
        Returns True if user cancels/confirms they're okay, False if countdown expires.
        """
        logger.info("Displaying 'Are You Okay?' prompt with 10-second countdown")
        
        if TKINTER_AVAILABLE:
            return self._show_gui_prompt()
        else:
            return self._show_console_prompt()

    def _show_gui_prompt(self) -> bool:
        """Display GUI prompt using Tkinter."""
        result = {"cancelled": False}
        
        def on_ok():
            result["cancelled"] = True
            root.destroy()
        
        root = tk.Tk()
        root.title("  Vehicle Crash Detected")
        root.geometry("400x200")
        root.configure(bg='#ff6b6b')
        
        # Main label
        label = tk.Label(
            root,
            text="Are You Okay?",
            font=("Arial", 24, "bold"),
            bg='#ff6b6b',
            fg='white'
        )
        label.pack(pady=20)
        
# Countdown label
        countdown_label = tk.Label(
            root,
            text="Sending alerts in: 10",
            font=("Arial", 16),
            bg='#ff6b6b',
            fg='white'
        )
        countdown_label.pack(pady=10)
        
        # OK button
        ok_button = tk.Button(
            root,
            text="I'm Okay - Cancel Alert",
            command=on_ok,
            font=("Arial", 12),
            bg='#2ecc71',
            fg='white',
            padx=10,
            pady=10
        )
        ok_button.pack(pady=20)
        
        # Countdown logic
        remaining = self.dead_man_switch_duration
        
        def update_countdown():
            nonlocal remaining
            if remaining <= 0:
                if not result["cancelled"]:
                    root.destroy()
                return
            
            countdown_label.config(text=f"Sending alerts in: {remaining}")
            remaining -= 1
            root.after(1000, update_countdown)
        
        root.after(1000, update_countdown)
        
        try:
            root.mainloop()
        except Exception as e:
            logger.error(f"GUI error: {e}")
        
        return result["cancelled"]

    def _show_console_prompt(self) -> bool:
        """Display console-based prompt."""
        print("\n" + "="*60)
        print("  VEHICLE CRASH DETECTED".center(60))
        print("="*60)
        print("\nAre you okay?".center(60))
        print("\nPress 'Y' to cancel alert or wait for 10-second countdown".center(60))
        print("="*60 + "\n")
        
        start_time = time.time()
        user_responded = False
        
        while time.time() - start_time < self.dead_man_switch_duration:
            remaining = int(self.dead_man_switch_duration - (time.time() - start_time))
            print(f"\r[{remaining}s] Emergency alert will be sent if not cancelled...", end="", flush=True)
            
            if keyboard.is_pressed('y'):
                user_responded = True
                print("\n Alert cancelled by user")
                break
            
            # Simple polling
            time.sleep(0.1)
        
        if not user_responded:
            print("\n Countdown expired")
        
        return user_responded

    def send_emergency_alerts(self, location: dict) -> None:
        """
        Send emergency alerts through multiple channels.

        Args:
            location: Dictionary with 'lat', 'lon', and 'address' keys
        """
        timestamp = datetime.now().isoformat()
        
        alert_data = {
            "timestamp": timestamp,
            "latitude": location["lat"],
            "longitude": location["lon"],
            "address": location.get("address", "Unknown"),
            "maps_link": self.alert_manager.generate_maps_link(location["lat"], location["lon"]),
            "vehicle_id": "DEMO-VEHICLE-001",  # Demo vehicle ID
        }
        
        logger.critical(f" Emergency Location: {alert_data['address']}")
        logger.critical(f"  Maps Link: {alert_data['maps_link']}")
        
        # Send SMS alerts
        logger.info(" Sending SMS alerts to emergency contacts...")
        self.alert_manager.send_sms_alerts(alert_data)
        
        # Send email alert if configured
        if self.alert_email:
            logger.info(f"Sending email alert to {self.alert_email}...")
            self.alert_manager.send_email_alert(alert_data)
        
        # Simulate emergency call
        self.alert_manager.mock_emergency_call(location)
        
        # Log to file for records
        self._log_incident_record(alert_data)

    def _log_incident_record(self, alert_data: dict) -> None:
        """
        Log incident record for later retrieval.

        Args:
            alert_data: Dictionary containing incident details
        """
        try:
            with open("incident_log.json", "a") as f:
                json.dump(alert_data, f, indent=2)
                f.write("\n---\n")
            logger.info("Incident record saved to incident_log.json")
        except Exception as e:
            logger.error(f"Failed to save incident record: {e}")

    def start(self) -> None:
        """Start the crash detection system."""
        logger.info("Starting Crash Detection System")
        logger.info("Press 'C' to simulate a crash impact")
        logger.info("System monitoring active...")
        
        # Start sensor monitoring in a separate thread
        sensor_thread = threading.Thread(target=self.sensor_monitoring_loop, daemon=True)
        sensor_thread.start()
        
        # Wait for thread to finish
        sensor_thread.join()
        
        logger.info("Crash Detection System stopped")

    def stop(self) -> None:
        """Stop the crash detection system."""
        self.is_running = False
        logger.info("Stopping Crash Detection System...")


def main():
    """Main entry point for the application."""
    # Configure logging
    setup_logging()
    
    # Emergency contacts (E.164 format for demo)
    emergency_contacts = [
        "+91 9877308925",  # Contact 1
        "+91 9877308925",  # Contact 2
    ]
    
    # Optional: email alert
    alert_email = "krishan2592@gmail.com"
    
    # Initialize system
    system = CrashDetectionSystem(emergency_contacts, alert_email)
    
    try:
        system.start()
    except KeyboardInterrupt:
        logger.info("System interrupted by user")
        system.stop()
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        system.stop()


if __name__ == "__main__":
    main()