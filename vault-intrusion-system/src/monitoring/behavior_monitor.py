import time
import threading
from collections import deque
from pynput import keyboard, mouse
from loguru import logger


class BehaviorMonitor:
    def __init__(self, config):
        self.config = config
        self.keystroke_events = deque(maxlen=1000)
        self.mouse_events = deque(maxlen=1000)
        self.is_monitoring = False
        self.keyboard_listener = None
        self.mouse_listener = None
        self.callbacks = []

    def start_monitoring(self):
        """Start behavioral monitoring"""
        try:
            self.is_monitoring = True

            # Start keyboard listener
            self.keyboard_listener = keyboard.Listener(
                on_press=self.on_key_press,
                on_release=self.on_key_release
            )
            self.keyboard_listener.start()

            # Start mouse listener
            self.mouse_listener = mouse.Listener(
                on_move=self.on_mouse_move,
                on_click=self.on_mouse_click,
                on_scroll=self.on_mouse_scroll
            )
            self.mouse_listener.start()

            logger.info("Behavior monitoring started")

        except Exception as e:
            logger.error(f"Failed to start behavior monitoring: {e}")
            self.stop_monitoring()

    def stop_monitoring(self):
        """Stop behavioral monitoring"""
        self.is_monitoring = False

        if self.keyboard_listener:
            self.keyboard_listener.stop()

        if self.mouse_listener:
            self.mouse_listener.stop()

        logger.info("Behavior monitoring stopped")

    def on_key_press(self, key):
        """Handle key press events"""
        if not self.is_monitoring:
            return

        try:
            event = {
                'type': 'key_press',
                'key': str(key),
                'timestamp': time.time(),
                'action': 'press'
            }
            self.keystroke_events.append(event)

        except Exception as e:
            logger.error(f"Key press handling error: {e}")

    def on_key_release(self, key):
        """Handle key release events"""
        if not self.is_monitoring:
            return

        try:
            event = {
                'type': 'key_release',
                'key': str(key),
                'timestamp': time.time(),
                'action': 'release'
            }
            self.keystroke_events.append(event)

        except Exception as e:
            logger.error(f"Key release handling error: {e}")

    def on_mouse_move(self, x, y):
        """Handle mouse movement events"""
        if not self.is_monitoring:
            return

        try:
            event = {
                'type': 'move',
                'x': x,
                'y': y,
                'timestamp': time.time(),
                'action': 'move'
            }
            self.mouse_events.append(event)

        except Exception as e:
            logger.error(f"Mouse move handling error: {e}")

    def on_mouse_click(self, x, y, button, pressed):
        """Handle mouse click events"""
        if not self.is_monitoring:
            return

        try:
            event = {
                'type': 'click',
                'x': x,
                'y': y,
                'button': str(button),
                'pressed': pressed,
                'timestamp': time.time(),
                'action': 'click'
            }
            self.mouse_events.append(event)

        except Exception as e:
            logger.error(f"Mouse click handling error: {e}")

    def on_mouse_scroll(self, x, y, dx, dy):
        """Handle mouse scroll events"""
        if not self.is_monitoring:
            return

        try:
            event = {
                'type': 'scroll',
                'x': x,
                'y': y,
                'dx': dx,
                'dy': dy,
                'timestamp': time.time(),
                'action': 'scroll'
            }
            self.mouse_events.append(event)

        except Exception as e:
            logger.error(f"Mouse scroll handling error: {e}")

    def get_recent_keystrokes(self, count=100):
        """Get recent keystroke events"""
        return list(self.keystroke_events)[-count:]

    def get_recent_mouse_events(self, count=100):
        """Get recent mouse events"""
        return list(self.mouse_events)[-count:]

    def clear_events(self):
        """Clear all monitored events"""
        self.keystroke_events.clear()
        self.mouse_events.clear()

    def register_callback(self, callback):
        """Register callback for behavioral analysis"""
        self.callbacks.append(callback)

    def analyze_behavior_pattern(self):
        """Analyze current behavior patterns"""
        keystrokes = self.get_recent_keystrokes(50)
        mouse_events = self.get_recent_mouse_events(100)

        # Calculate basic statistics
        stats = {
            'keystroke_count': len(keystrokes),
            'mouse_event_count': len(mouse_events),
            'session_duration': time.time() - (keystrokes[0]['timestamp'] if keystrokes else time.time())
        }

        return stats