import pyttsx3
import speech_recognition as sr
import os
import webbrowser
import datetime
import pyautogui
import time
from GeminiAI import gemini_response
from database import AssistantDB
from better_speak import speak

engine = pyttsx3.init("sapi5")
voices = engine.getProperty("voices")
engine.setProperty("voice",voices[1].id)
engine.setProperty("rate",160)


def takeCommand():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening......")
        r.pause_threshold = 1
        r.energy_threshold = 300
        audio = r.listen(source, timeout=5, phrase_time_limit=5)

    try:
        print("Understanding...")
        # Add timeout for recognition
        query = r.recognize_google(audio, language='en-in')
        print(f"You Said: {query}\n")
    except sr.WaitTimeoutError:
        print("Listening timeout - no speech detected")
        return "None"
    except sr.UnknownValueError:
        print("Could not understand audio")
        return "None"
    except sr.RequestError as e:
        print(f"Could not request results; {e}")
        return "None"
    except Exception as e:
        print(f"Error: {e}")
        return "None"
    return query

if __name__ == "__main__":
    db = AssistantDB()
    
    # Greeting based on time
    hour = int(datetime.datetime.now().hour)
    user_name = db.get_profile("name")
    
    if hour >= 0 and hour < 12:
        greeting = "Good morning"
    elif hour >= 12 and hour < 17:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"
    
    if user_name:
        speak(f"{greeting} {user_name}! I am Sam, your AI assistant. How can I help you today?")
    else:
        speak(f"{greeting}! I am Sam, your AI assistant. How can I help you today?")
    
    while True:
        query = takeCommand().lower()
        
        if query == "none":
            continue
            
        print(f"Processing: {query}")
        response = ""
        
        # Exit commands
        if "exit" in query or "quit" in query or "bye" in query or "go to sleep" in query:
            response = "Goodbye sir"
            speak(response)
            db.save_conversation(query, response)
            db.close()
            break
        
        # User profile (BEFORE Gemini to avoid conflict)
        elif "my name is" in query:
            print("[DEBUG] Setting name...")
            name = query.replace("my name is", "").strip()
            print(f"[DEBUG] Extracted name: '{name}'")
            db.set_profile("name", name)
            response = f"Nice to meet you {name}"
            print(f"[DEBUG] Response: {response}")
            speak(response)
            db.save_conversation(query, response)
        
        elif "what is my name" in query:
            print("[DEBUG] Checking name in database...")
            name = db.get_profile("name")
            print(f"[DEBUG] Found name: {name}")
            if name:
                response = f"Your name is {name}"
            else:
                response = "I don't know your name yet"
            print(f"[DEBUG] Response: {response}")
            speak(response)
            db.save_conversation(query, response)
        
        # Memory commands (BEFORE Gemini)
        elif "remember that" in query or "remember this" in query:
            memory = query.replace("remember that", "").replace("remember this", "").strip()
            db.remember("note", memory)
            response = f"I will remember that {memory}"
            speak(response)
            db.save_conversation(query, response)
        
        elif "what do you remember" in query or "recall" in query:
            memories = db.get_all_memories()
            if memories:
                response = "I remember: " + ", ".join([f"{k}: {v}" for k, v in memories])
                speak(response)
            else:
                response = "I don't have any memories yet"
                speak(response)
            db.save_conversation(query, response)
        
        # Conversation history
        elif "show history" in query or "conversation history" in query:
            convos = db.get_recent_conversations(5)
            response = "Recent conversations: "
            for timestamp, user_q, asst_r in convos:
                print(f"{timestamp}: You: {user_q}")
            speak("Check the terminal for recent conversations")
            db.save_conversation(query, response)
        
        # Gemini AI commands (AFTER specific commands)
        elif "tell me about" in query or "explain" in query or "what is" in query or "who is" in query:
            print("Gemini command detected!")
            response = gemini_response(query)
            db.save_conversation(query, response if response else "Gemini response")
            
        elif "answer this" in query or "solve this" in query:
            speak("What is your question sir?")
            question = takeCommand()
            response = gemini_response(question)
            db.save_conversation(query + " -> " + question, response if response else "Gemini response")
        
        # Greeting commands (make them more specific to avoid conflicts)
        elif query in ["hello", "hi", "hey", "hello sam", "hi sam", "hey sam"]:
            hour = int(datetime.datetime.now().hour)
            if hour >= 0 and hour < 12:
                response = "Good morning sir! How are you?"
            elif hour >= 12 and hour < 17:
                response = "Good afternoon sir! How are you?"
            else:
                response = "Good evening sir! How are you?"
            speak(response)
            db.save_conversation(query, response)
        
        elif "how are you" in query or "how r u" in query:
            responses = [
                "I am perfect sir, how can I help you?",
                "I'm doing great! Ready to assist you!",
                "I'm excellent! What can I do for you today?"
            ]
            import random
            response = random.choice(responses)
            speak(response)
            db.save_conversation(query, response)
        
        elif "i am fine" in query or "i'm fine" in query or "i am good" in query:
            response = "That's great to hear sir! How can I help you today?"
            speak(response)
            db.save_conversation(query, response)
        
        elif "thank you" in query or "thanks" in query:
            responses = [
                "You are welcome sir!",
                "Happy to help sir!",
                "Anytime sir!",
                "My pleasure sir!"
            ]
            import random
            response = random.choice(responses)
            speak(response)
            db.save_conversation(query, response)
        
        elif "good morning" in query:
            response = "Good morning sir! Have a wonderful day ahead!"
            speak(response)
            db.save_conversation(query, response)
        
        elif "good night" in query:
            response = "Good night sir! Sleep well and sweet dreams!"
            speak(response)
            db.save_conversation(query, response)
        
        elif "who are you" in query or "what are you" in query:
            response = "I am Sam, your personal AI assistant. I'm here to help you with various tasks!"
            speak(response)
            db.save_conversation(query, response)
        
        elif "what can you do" in query or "your features" in query:
            response = "I can search the web, control your browser, play videos, take screenshots, remember things, answer questions using AI, and much more!"
            speak(response)
            db.save_conversation(query, response)
        
        # Browser commands
        elif "open google" in query:
            webbrowser.open("google.com")
            speak("Opening Google")
        elif "open youtube" in query:
            webbrowser.open("youtube.com")
            speak("Opening YouTube")
        elif "open instagram" in query or "open insta" in query:
            webbrowser.open("instagram.com")
            speak("Opening Instagram")
        elif "open facebook" in query:
            webbrowser.open("facebook.com")
            speak("Opening Facebook")
        elif "open twitter" in query:
            webbrowser.open("twitter.com")
            speak("Opening Twitter")
        elif "open chrome" in query:
            os.startfile(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
            speak("Opening Chrome")
        
        # Google search
        elif "google search" in query or "search for" in query:
            search_query = query.replace("google search", "").replace("search for", "").strip()
            if search_query:
                webbrowser.open(f"https://www.google.com/search?q={search_query}")
                speak(f"Searching for {search_query}")
            else:
                speak("What should I search for?")
        
        # YouTube search
        elif "youtube search" in query or "search on youtube" in query:
            search_query = query.replace("youtube search", "").replace("search on youtube", "").strip()
            if search_query:
                webbrowser.open(f"https://www.youtube.com/results?search_query={search_query}")
                speak(f"Searching YouTube for {search_query}")
            else:
                speak("What should I search on YouTube?")
        
        # Window controls
        elif "close this app" in query or "close this window" in query or "close window" in query:
            pyautogui.hotkey('alt', 'F4')
            speak("Closing window")
        elif "close tab" in query:
            pyautogui.hotkey('ctrl', 'w')
            speak("Tab closed")
        elif "close chrome" in query or "close browser" in query:
            os.system("taskkill /f /im chrome.exe")
            speak("Chrome closed")
        elif "maximize window" in query:
            pyautogui.hotkey('alt', 'space')
            time.sleep(0.5)
            pyautogui.press('x')
            speak("Window maximized")
        elif "minimize window" in query:
            pyautogui.hotkey('alt', 'space')
            time.sleep(0.5)
            pyautogui.press('n')
            speak("Window minimized")
        elif "next tab" in query:
            pyautogui.hotkey('ctrl', 'tab')
        elif "previous tab" in query:
            pyautogui.hotkey('ctrl', 'shift', 'tab')
        
        # Time
        elif "time" in query:
            strTime = datetime.datetime.now().strftime("%H:%M")
            speak(f"Sir, the time is {strTime}")
        
        # Media controls
        elif "pause" in query or "pause video" in query:
            pyautogui.press("k")
            speak("video paused")
        elif "play" in query or "play video" in query:
            pyautogui.press("k")
            speak("video played")
        elif "mute" in query or "mute video" in query:
            pyautogui.press("m")
            speak("video muted")
        elif "unmute" in query:
            pyautogui.press("m")
            speak("video unmuted")
        elif "full screen" in query or "fullscreen" in query:
            pyautogui.press("f")
            speak("full screen mode")
        
        # Volume controls
        elif "volume up" in query or "increase volume" in query:
            from keyboard import volumeup
            speak("Turning volume up sir")
            volumeup()
        elif "volume down" in query or "decrease volume" in query:
            from keyboard import volumedown
            speak("Turning volume down sir")
            volumedown()
        
        # Type feature
        elif "type" in query:
            text_to_type = query.replace("type", "").strip()
            if text_to_type:
                pyautogui.typewrite(text_to_type, interval=0.1)
                speak(f"Typed {text_to_type}")
            else:
                speak("What should I type sir?")
        
        # Press key
        elif "press enter" in query:
            pyautogui.press("enter")
            speak("Enter pressed")
        elif "press space" in query or "spacebar" in query:
            pyautogui.press("space")
        elif "press escape" in query:
            pyautogui.press("escape")
        
        # Scroll commands
        elif "scroll down" in query:
            pyautogui.scroll(-300)  # Negative for down
            speak("Scrolling down")
        elif "scroll up" in query:
            pyautogui.scroll(300)  # Positive for up
            speak("Scrolling up")
        elif "scroll to top" in query or "go to top" in query:
            pyautogui.press("home")
            speak("Scrolled to top")
        elif "scroll to bottom" in query or "go to bottom" in query:
            pyautogui.press("end")
            speak("Scrolled to bottom")
        
        # Page navigation
        elif "page down" in query:
            pyautogui.press("pagedown")
        elif "page up" in query:
            pyautogui.press("pageup")
        elif "go back" in query or "back" in query:
            pyautogui.hotkey('alt', 'left')
            speak("Going back")
        elif "go forward" in query or "forward" in query:
            pyautogui.hotkey('alt', 'right')
            speak("Going forward")
        elif "refresh" in query or "reload" in query:
            pyautogui.hotkey('ctrl', 'r')
            speak("Page refreshed")
        
        # Zoom commands
        elif "zoom in" in query:
            pyautogui.hotkey('ctrl', '+')
            speak("Zooming in")
        elif "zoom out" in query:
            pyautogui.hotkey('ctrl', '-')
            speak("Zooming out")
        elif "reset zoom" in query:
            pyautogui.hotkey('ctrl', '0')
            speak("Zoom reset")
        
        # Copy-Paste commands
        elif "copy" in query and "this" in query:
            pyautogui.hotkey('ctrl', 'c')
            speak("Copied")
        elif "paste" in query:
            pyautogui.hotkey('ctrl', 'v')
            speak("Pasted")
        elif "cut" in query:
            pyautogui.hotkey('ctrl', 'x')
            speak("Cut")
        elif "select all" in query:
            pyautogui.hotkey('ctrl', 'a')
            speak("Selected all")
        elif "undo" in query:
            pyautogui.hotkey('ctrl', 'z')
            speak("Undone")
        elif "redo" in query:
            pyautogui.hotkey('ctrl', 'y')
            speak("Redone")
        
        # Search
        elif "find" in query or "search on page" in query:
            pyautogui.hotkey('ctrl', 'f')
            speak("Search opened")
        
        # New window/tab
        elif "new tab" in query or "open new tab" in query:
            pyautogui.hotkey('ctrl', 't')
            speak("New tab opened")
        elif "new window" in query or "open new window" in query:
            pyautogui.hotkey('ctrl', 'n')
            speak("New window opened")
        elif "incognito" in query or "private window" in query:
            pyautogui.hotkey('ctrl', 'shift', 'n')
            speak("Incognito window opened")
        
        # News
        elif "news" in query:
            from NewsRead import latestnews
            latestnews()
        
        # Translator
        elif "translate" in query:
            from Translator import translategl
            query = query.replace("translate","")
            translategl(query)
        
        # Screenshot
        elif "screenshot" in query or "take screenshot" in query:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.jpg"
            im = pyautogui.screenshot()
            im.save(filename)
            speak(f"Screenshot saved as {filename}")
        
        # Camera photo
        elif "click photo" in query or "take photo" in query or "click my photo" in query or "open camera" in query:
            speak("Opening camera")
            try:
                # Try opening Windows Camera app directly
                os.system("start microsoft.windows.camera:")
                time.sleep(3)
                speak("Say cheese!")
                time.sleep(1)
                pyautogui.press("enter")  # Take photo
                speak("Photo clicked")
            except Exception as e:
                print(f"Camera error: {e}")
                speak("Unable to open camera")
        
        # WhatsApp
        elif "open whatsapp" in query:
            webbrowser.open("https://web.whatsapp.com")
            speak("Opening WhatsApp Web")
        elif "send whatsapp message" in query or "whatsapp message" in query:
            speak("Opening WhatsApp")
            from Whatsapp import sendMessage
            sendMessage()
        
        # Alarm
        elif "set an alarm" in query:
            speak("Set the time")
            a = input("Please tell the time (HH:MM:SS format): ")
            timehere = open("Alarmtext.txt","w")
            timehere.write(a)
            timehere.close()
            os.startfile("alarm.py")
            speak("Alarm set sir")
        
        else:
            speak("I didn't understand that command")
