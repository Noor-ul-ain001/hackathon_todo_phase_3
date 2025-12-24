"""
Voice command interface for the todo application.

Provides speech recognition capabilities to convert voice commands to CLI commands.
"""

import sys
import threading
import queue
from typing import Optional, Callable
from .cli import TodoCLI
from .messages import error_validation


class VoiceCommandInterface:
    """
    Provides voice command functionality for the todo application.
    
    This class handles speech recognition and converts voice commands to CLI commands.
    """
    
    def __init__(self, cli: TodoCLI):
        """
        Initialize the voice command interface.
        
        Args:
            cli: The CLI instance to execute commands on
        """
        self.cli = cli
        self.listening = False
        self.command_queue = queue.Queue()
        
        # Try to import speech recognition - if not available, voice won't work
        try:
            import speech_recognition as sr
            self.speech_recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            self.speech_available = True
        except ImportError:
            self.speech_available = False
            print("Voice commands require 'speech_recognition' library. Install with: pip install speech_recognition")
            print("Also need PyAudio: pip install pyaudio")
    
    def is_available(self) -> bool:
        """
        Check if speech recognition is available.
        
        Returns:
            True if speech recognition libraries are available
        """
        return self.speech_available
    
    def start_listening(self) -> None:
        """
        Start listening for voice commands in a background thread.
        """
        if not self.speech_available:
            print(error_validation("Speech recognition not available. Install required packages."))
            return
            
        self.listening = True
        self.listening_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listening_thread.start()
        print("Voice command interface started. Say 'help' for voice commands or 'quit' to exit.")
    
    def stop_listening(self) -> None:
        """
        Stop listening for voice commands.
        """
        self.listening = False
    
    def _listen_loop(self) -> None:
        """
        Main loop for listening to voice commands.
        """
        with self.microphone as source:
            self.speech_recognizer.adjust_for_ambient_noise(source)
        
        while self.listening:
            try:
                with self.microphone as source:
                    # Listen for audio
                    audio = self.speech_recognizer.listen(source, timeout=1.0, phrase_time_limit=5.0)
                
                # Try to recognize the speech
                try:
                    text = self.speech_recognizer.recognize_google(audio)
                    self._process_voice_command(text.lower().strip())
                except:
                    # If recognition fails, continue listening
                    continue
            except:
                # If listening times out, continue the loop
                continue
    
    def _process_voice_command(self, text: str) -> None:
        """
        Process the recognized voice command and convert to CLI command.
        
        Args:
            text: The recognized text from speech
        """
        # Map voice commands to CLI commands
        if "add task" in text or "add" in text:
            # Extract the task title and description
            task_text = text.replace("add task", "").replace("add", "").strip()
            if task_text:
                # Split into title and description if there's a separator
                parts = task_text.split("with description") if "with description" in task_text else [task_text]
                title = parts[0].strip().strip('"').strip("'")
                description = parts[1].strip().strip('"').strip("'") if len(parts) > 1 else ""
                
                # Add the task
                if description:
                    command = ["add", title, description]
                else:
                    command = ["add", title]
                
                print(f"Recognized: add task '{title}'{' with description: ' + description if description else ''}")
                self.cli.run(command)
        
        elif "list tasks" in text or "show tasks" in text or "list" in text:
            print("Recognized: list tasks")
            self.cli.run(["list"])
        
        elif "complete task" in text or "mark complete" in text:
            # Extract task ID
            import re
            matches = re.findall(r'\d+', text)
            if matches:
                task_id = int(matches[0])
                print(f"Recognized: complete task {task_id}")
                self.cli.run(["complete", str(task_id)])
        
        elif "delete task" in text or "remove task" in text:
            # Extract task ID
            import re
            matches = re.findall(r'\d+', text)
            if matches:
                task_id = int(matches[0])
                print(f"Recognized: delete task {task_id}")
                self.cli.run(["delete", str(task_id)])
        
        elif "update task" in text:
            # Extract task ID, field, and value
            import re
            id_matches = re.findall(r'\d+', text)
            if id_matches:
                task_id = id_matches[0]
                
                # Check if updating title or description
                if "title" in text:
                    # Extract the new title
                    start_idx = text.find("to") + 3 if "to" in text else -1
                    if start_idx > 2:
                        new_value = text[start_idx:].strip()
                        print(f"Recognized: update task {task_id} title to '{new_value}'")
                        self.cli.run(["update", task_id, "title", new_value])
                
                elif "description" in text:
                    # Extract the new description
                    start_idx = text.find("to") + 3 if "to" in text else -1
                    if start_idx > 2:
                        new_value = text[start_idx:].strip()
                        print(f"Recognized: update task {task_id} description to '{new_value}'")
                        self.cli.run(["update", task_id, "description", new_value])
        
        elif "quit" in text or "exit" in text or "stop" in text:
            print("Recognized: quit")
            self.listening = False
            print("Stopping voice command interface...")
        
        elif "help" in text:
            print("Voice Commands Help:")
            print("  - 'add task [title] [with description] [description]' - Add a new task")
            print("  - 'list tasks' or 'show tasks' - List all tasks")
            print("  - 'complete task [id]' - Mark task as complete")
            print("  - 'delete task [id]' - Delete a task")
            print("  - 'update task [id] title to [new title]' - Update task title")
            print("  - 'update task [id] description to [new description]' - Update task description")
            print("  - 'quit' or 'exit' - Exit voice mode")
            print("  - 'help' - Show this help")
    
    def run_voice_mode(self) -> int:
        """
        Run the application in voice command mode.
        
        Returns:
            Exit code (0 for success, non-zero for error)
        """
        if not self.speech_available:
            print(error_validation("Speech recognition not available. Install required packages."))
            return 1
        
        print("Starting voice command mode...")
        print("Say 'help' for voice commands or 'quit' to exit.")
        
        self.start_listening()
        
        try:
            while self.listening:
                # Keep the main thread alive
                import time
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\nStopping voice command interface...")
        finally:
            self.stop_listening()
        
        return 0