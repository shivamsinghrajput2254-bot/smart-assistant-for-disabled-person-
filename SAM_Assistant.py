"""
Smart Assistant for Disabled People
Voice Controlled AI Assistant with GUI
Developed by SHIV
"""

import tkinter as tk
import threading
import pyttsx3
import speech_recognition as sr
import os
import webbrowser
import datetime
import pyautogui
import time
import queue
from GeminiAI import gemini_response
from database import AssistantDB
from jarvis_gui import create_jarvis_gui

# Global speech queue
speech_queue = queue.Queue()
is_speaking = False
stop_speech_flag = False

def speak_text(text):
    """Speak in separate thread with fresh engine"""
    global is_speaking, stop_speech_flag
    try:
        print(f"[SPEAKING]: {text}")
        is_speaking = True
        
        # Create fresh engine
        engine = pyttsx3.init('sapi5')
        voices = engine.getProperty('voices')
        engine.setProperty('voice', voices[1].id)
        engine.setProperty('rate', 160)
        
        # Split into sentences for interruptible speech
        sentences = text.split('.')
        for sentence in sentences:
            if stop_speech_flag:
                print("Speech interrupted!")
                break
            if sentence.strip():
                engine.say(sentence.strip())
                engine.runAndWait()
        
        engine.stop()
        del engine
        
        # Wait a bit after speaking to avoid echo
        time.sleep(0.5)
        
        is_speaking = False
        print("Done speaking!")
    except Exception as e:
        print(f"Speech error: {e}")
        is_speaking = False

class SmartAssistant:
    def __init__(self, gui):
        self.gui = gui
        self.db = AssistantDB()
        self.running = True
        self.stop_speaking_flag = False
        
        # Set stop callback
        self.gui.set_stop_callback(self.stop_speaking)
        
    def takeCommand(self):
        """Take voice command - skip if currently speaking"""
        global is_speaking
        
        # Don't listen while speaking
        if is_speaking:
            print("Skipping listen - currently speaking")
            return "None"
        
        r = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                self.gui.update_status("Listening", "#00ffff")
                print("Listening......")
                r.pause_threshold = 1
                r.energy_threshold = 300
                
                try:
                    audio = r.listen(source, timeout=5, phrase_time_limit=5)
                except sr.WaitTimeoutError:
                    print("No speech detected")
                    self.gui.update_status("Standby", "#888888")
                    return "None"

            self.gui.update_status("Processing", "#ffaa00")
            print("Understanding...")
            query = r.recognize_google(audio, language='en-in')
            print(f"You Said: {query}\n")
            self.gui.update_user_text(query)
            return query
            
        except sr.UnknownValueError:
            print("Could not understand")
            self.gui.update_status("Standby", "#888888")
            return "None"
        except Exception as e:
            print(f"Error: {e}")
            self.gui.update_status("Standby", "#888888")
            return "None"
    
    def stop_speaking(self):
        """Stop speaking immediately"""
        global stop_speech_flag, is_speaking
        self.stop_speaking_flag = True
        stop_speech_flag = True
        
        # Clear queue
        while not speech_queue.empty():
            try:
                speech_queue.get_nowait()
            except:
                break
        print("Stopping speech...")
    
    def respond(self, text):
        """Update GUI and queue speech"""
        global stop_speech_flag
        self.stop_speaking_flag = False
        stop_speech_flag = False
        self.gui.update_status("Speaking", "#00ff88")
        self.gui.update_assistant_text(text)
        
        # Queue speech
        speech_queue.put(text)
    
    def process_command(self, query):
        """Process voice commands"""
        query = query.lower()
        response = ""
        
        # Exit commands
        if "exit" in query or "quit" in query or "bye" in query or "go to sleep" in query:
            response = "Goodbye sir. Shutting down."
            self.respond(response)
            self.db.save_conversation(query, response)
            time.sleep(2)
            self.db.close()
            self.running = False
            self.gui.root.quit()
            return
        
        # User profile
        elif "my name is" in query:
            name = query.replace("my name is", "").strip()
            self.db.set_profile("name", name)
            response = f"Nice to meet you {name}"
            self.respond(response)
            self.db.save_conversation(query, response)
        
        elif "what is my name" in query:
            name = self.db.get_profile("name")
            response = f"Your name is {name}" if name else "I don't know your name yet"
            self.respond(response)
            self.db.save_conversation(query, response)
        
        # Memory commands
        elif "remember that" in query or "remember this" in query:
            memory = query.replace("remember that", "").replace("remember this", "").strip()
            self.db.remember("note", memory)
            response = f"I will remember that {memory}"
            self.respond(response)
            self.db.save_conversation(query, response)
        
        elif "what do you remember" in query:
            memories = self.db.get_all_memories()
            if memories:
                response = "I remember: " + ", ".join([f"{v}" for k, v in memories])
            else:
                response = "I don't have any memories yet"
            self.respond(response)
            self.db.save_conversation(query, response)
        
        # Greetings
        elif query in ["hello", "hi", "hey", "hello sam", "hi sam"]:
            hour = int(datetime.datetime.now().hour)
            if hour >= 0 and hour < 12:
                response = "Good morning sir! How are you?"
            elif hour >= 12 and hour < 17:
                response = "Good afternoon sir! How are you?"
            else:
                response = "Good evening sir! How are you?"
            self.respond(response)
            self.db.save_conversation(query, response)
        
        elif "how are you" in query:
            response = "I am perfect sir, ready to assist you!"
            self.respond(response)
            self.db.save_conversation(query, response)
        
        elif "i am fine" in query or "i'm fine" in query or "i am good" in query:
            response = "That's wonderful to hear! How can I help you today?"
            self.respond(response)
            self.db.save_conversation(query, response)
        
        elif "thank you" in query or "thanks" in query:
            response = "You are welcome sir!"
            self.respond(response)
            self.db.save_conversation(query, response)
        
        elif "good morning" in query:
            response = "Good morning sir! Have a wonderful day ahead!"
            self.respond(response)
            self.db.save_conversation(query, response)
        
        elif "good night" in query:
            response = "Good night sir! Sleep well and sweet dreams!"
            self.respond(response)
            self.db.save_conversation(query, response)
        
        elif "who are you" in query or "what are you" in query:
            response = "I am your Smart Assistant, designed to help disabled people with voice commands. I can search the web, control your computer, answer questions, and much more!"
            self.respond(response)
            self.db.save_conversation(query, response)
        
        elif "what can you do" in query or "your features" in query or "help me" in query:
            response = "I can open websites, search Google, control your browser, type text, copy-paste, take screenshots, answer questions using AI, remember things, and help you with daily tasks!"
            self.respond(response)
            self.db.save_conversation(query, response)
        
        # Browser commands
        elif "open google" in query:
            webbrowser.open("google.com")
            response = "Opening Google"
            self.respond(response)
        
        elif "open youtube" in query:
            webbrowser.open("youtube.com")
            response = "Opening YouTube"
            self.respond(response)
        
        elif "open instagram" in query:
            webbrowser.open("instagram.com")
            response = "Opening Instagram"
            self.respond(response)
        
        elif "open chrome" in query:
            try:
                chrome_paths = [
                    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                    r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
                ]
                chrome_opened = False
                for path in chrome_paths:
                    if os.path.exists(path):
                        os.startfile(path)
                        chrome_opened = True
                        break
                
                if chrome_opened:
                    response = "Opening Chrome"
                else:
                    webbrowser.open("google.com")
                    response = "Opening browser"
                self.respond(response)
            except Exception as e:
                webbrowser.open("google.com")
                response = "Opening browser"
                self.respond(response)
        
        elif "open chatgpt" in query or "open chat gpt" in query:
            webbrowser.open("https://chat.openai.com")
            response = "Opening ChatGPT"
            self.respond(response)
        
        elif "open github" in query:
            webbrowser.open("github.com")
            response = "Opening GitHub"
            self.respond(response)
        
        elif "open linkedin" in query:
            webbrowser.open("linkedin.com")
            response = "Opening LinkedIn"
            self.respond(response)
        
        # Search
        elif "google search" in query or "search for" in query:
            search_query = query.replace("google search", "").replace("search for", "").strip()
            if search_query:
                webbrowser.open(f"https://www.google.com/search?q={search_query}")
                response = f"Searching for {search_query}"
                self.respond(response)
        
        elif "search chatgpt" in query or "ask chatgpt" in query:
            search_query = query.replace("search chatgpt", "").replace("ask chatgpt", "").strip()
            if search_query:
                webbrowser.open(f"https://chat.openai.com/?q={search_query}")
                response = f"Opening ChatGPT for {search_query}"
                self.respond(response)
            else:
                webbrowser.open("https://chat.openai.com")
                response = "Opening ChatGPT"
                self.respond(response)
        
        # Window controls
        elif "close this window" in query or "close window" in query:
            pyautogui.hotkey('alt', 'F4')
            response = "Closing window"
            self.respond(response)
        
        elif "minimize window" in query:
            pyautogui.hotkey('alt', 'space')
            time.sleep(0.3)
            pyautogui.press('n')
            response = "Window minimized"
            self.respond(response)
        
        # Media controls
        elif "pause" in query:
            pyautogui.press("k")
            response = "Video paused"
            self.respond(response)
        
        elif "play" in query:
            pyautogui.press("k")
            response = "Video playing"
            self.respond(response)
        
        # Volume
        elif "volume up" in query:
            from keyboard import volumeup
            volumeup()
            response = "Volume increased"
            self.respond(response)
        
        elif "volume down" in query:
            from keyboard import volumedown
            volumedown()
            response = "Volume decreased"
            self.respond(response)
        
        # Scroll
        elif "scroll down" in query:
            pyautogui.scroll(-300)
            response = "Scrolling down"
            self.respond(response)
        
        elif "scroll up" in query:
            pyautogui.scroll(300)
            response = "Scrolling up"
            self.respond(response)
        
        # Copy-Paste commands
        elif "copy everything" in query or "copy all" in query:
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.2)
            pyautogui.hotkey('ctrl', 'c')
            response = "Copied everything"
            self.respond(response)
        
        elif "copy this" in query or "copy that" in query:
            pyautogui.hotkey('ctrl', 'c')
            response = "Copied to clipboard"
            self.respond(response)
        
        elif "paste" in query or "paste it" in query:
            pyautogui.hotkey('ctrl', 'v')
            response = "Pasted"
            self.respond(response)
        
        elif "cut" in query or "cut this" in query:
            pyautogui.hotkey('ctrl', 'x')
            response = "Cut to clipboard"
            self.respond(response)
        
        elif "select all" in query:
            pyautogui.hotkey('ctrl', 'a')
            response = "Selected all"
            self.respond(response)
        
        elif "undo" in query:
            pyautogui.hotkey('ctrl', 'z')
            response = "Undone"
            self.respond(response)
        
        elif "redo" in query:
            pyautogui.hotkey('ctrl', 'y')
            response = "Redone"
            self.respond(response)
        
        # Type command
        elif "type" in query:
            text_to_type = query.replace("type", "").strip()
            if text_to_type:
                pyautogui.typewrite(text_to_type, interval=0.05)
                response = f"Typed: {text_to_type}"
                self.respond(response)
            else:
                response = "What should I type?"
                self.respond(response)
        
        # Keyboard press commands
        elif "press enter" in query or "hit enter" in query:
            pyautogui.press('enter')
            response = "Enter pressed"
            self.respond(response)
        
        elif "press space" in query or "spacebar" in query:
            pyautogui.press('space')
            response = "Space pressed"
            self.respond(response)
        
        elif "press tab" in query or "hit tab" in query:
            pyautogui.press('tab')
            response = "Tab pressed"
            self.respond(response)
        
        elif "press escape" in query or "hit escape" in query:
            pyautogui.press('escape')
            response = "Escape pressed"
            self.respond(response)
        
        elif "press backspace" in query or "delete" in query:
            pyautogui.press('backspace')
            response = "Backspace pressed"
            self.respond(response)
        
        elif "press delete" in query:
            pyautogui.press('delete')
            response = "Delete pressed"
            self.respond(response)
        
        elif "press home" in query:
            pyautogui.press('home')
            response = "Home pressed"
            self.respond(response)
        
        elif "press end" in query:
            pyautogui.press('end')
            response = "End pressed"
            self.respond(response)
        
        elif "arrow up" in query or "up arrow" in query:
            pyautogui.press('up')
            response = "Up arrow pressed"
            self.respond(response)
        
        elif "arrow down" in query or "down arrow" in query:
            pyautogui.press('down')
            response = "Down arrow pressed"
            self.respond(response)
        
        elif "arrow left" in query or "left arrow" in query:
            pyautogui.press('left')
            response = "Left arrow pressed"
            self.respond(response)
        
        elif "arrow right" in query or "right arrow" in query:
            pyautogui.press('right')
            response = "Right arrow pressed"
            self.respond(response)
        
        # VS Code commands
        elif "open vs code" in query or "open vscode" in query:
            try:
                os.system("code")
                response = "Opening VS Code"
                self.respond(response)
            except:
                response = "VS Code not found"
                self.respond(response)
        
        elif "paste in vs code" in query or "paste code" in query:
            os.system("code")
            time.sleep(2)
            pyautogui.hotkey('ctrl', 'v')
            response = "Pasted in VS Code"
            self.respond(response)
        
        elif "run code" in query or "run program" in query:
            pyautogui.press('f5')
            response = "Running code"
            self.respond(response)
        
        elif "run python" in query or "run python file" in query:
            pyautogui.hotkey('ctrl', 'f5')
            response = "Running Python file"
            self.respond(response)
        
        elif "save file" in query or "save code" in query:
            pyautogui.hotkey('ctrl', 's')
            response = "File saved"
            self.respond(response)
        
        elif "new file" in query:
            pyautogui.hotkey('ctrl', 'n')
            response = "New file created"
            self.respond(response)
        
        elif "close file" in query:
            pyautogui.hotkey('ctrl', 'w')
            response = "File closed"
            self.respond(response)
        
        # Screenshot
        elif "screenshot" in query:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.jpg"
            im = pyautogui.screenshot()
            im.save(filename)
            response = f"Screenshot saved"
            self.respond(response)
        
        # Time
        elif "time" in query:
            strTime = datetime.datetime.now().strftime("%H:%M")
            response = f"The time is {strTime}"
            self.respond(response)
        
        # Gemini AI
        elif "tell me about" in query or "explain" in query or "what is" in query or "who is" in query:
            self.gui.update_status("Processing", "#ffaa00")
            self.gui.update_assistant_text("Thinking...")
            ai_response = gemini_response(query)
            if ai_response:
                global stop_speech_flag
                self.stop_speaking_flag = False
                stop_speech_flag = False
                self.gui.update_status("Speaking", "#00ff88")
                self.gui.update_assistant_text(ai_response)
                
                # Queue speech
                speech_queue.put(ai_response)
                
                self.db.save_conversation(query, ai_response)
        
        else:
            response = "I didn't understand that command"
            self.respond(response)
    
    def run(self):
        """Main loop"""
        # Wait for GUI to be ready
        time.sleep(1)
        
        # Greeting
        hour = int(datetime.datetime.now().hour)
        user_name = self.db.get_profile("name")
        
        if hour >= 0 and hour < 12:
            greeting = "Good morning"
        elif hour >= 12 and hour < 17:
            greeting = "Good afternoon"
        else:
            greeting = "Good evening"
        
        if user_name:
            initial_greeting = f"{greeting} {user_name}! I am your Smart Assistant, here to help you."
        else:
            initial_greeting = f"{greeting}! I am your Smart Assistant, here to help you."
        
        self.respond(initial_greeting)
        
        # Wait for greeting to complete
        global is_speaking
        wait_count = 0
        while (is_speaking or not speech_queue.empty()) and wait_count < 100:
            time.sleep(0.1)
            wait_count += 1
        
        # Extra delay after greeting
        time.sleep(1)
        
        # Main command loop
        while self.running:
            query = self.takeCommand()
            
            if query != "None":
                self.process_command(query)
            
            # Small delay to avoid rapid loops
            time.sleep(0.1)

def main():
    # Create GUI
    root, gui = create_jarvis_gui()
    
    # Create assistant
    assistant = SmartAssistant(gui)
    
    # Speech processing
    def process_speech():
        """Process speech queue"""
        global is_speaking, stop_speech_flag
        try:
            if not is_speaking and not speech_queue.empty():
                text = speech_queue.get_nowait()
                stop_speech_flag = False
                # Speak in separate thread
                threading.Thread(target=speak_text, args=(text,), daemon=True).start()
        except queue.Empty:
            pass
        except Exception as e:
            print(f"Queue error: {e}")
        
        # Schedule next check
        root.after(100, process_speech)
    
    # Update GUI status after speaking
    def check_speaking_status():
        """Check if speaking is done and update GUI"""
        global is_speaking
        # Only set to Standby if not speaking AND queue is empty
        # Don't override if status is already Listening or Processing
        current_status = gui.canvas.itemcget(gui.status_indicator, 'text')
        if not is_speaking and speech_queue.empty():
            # Only update to Standby if not currently Listening or Processing
            if current_status not in ["[ LISTENING ]", "[ PROCESSING ]"]:
                gui.update_status("Standby", "#888888")
        root.after(200, check_speaking_status)
    
    # Start speech processing
    root.after(100, process_speech)
    root.after(200, check_speaking_status)
    
    # Run assistant in separate thread
    assistant_thread = threading.Thread(target=assistant.run, daemon=True)
    assistant_thread.start()
    
    # Start GUI
    root.mainloop()

if __name__ == "__main__":
    main()
