import pyttsx3

def speak(audio):
    """Simple speak function - creates new engine each time"""
    print(f"[SPEAKING]: {audio}")
    try:
        engine = pyttsx3.init('sapi5')
        voices = engine.getProperty('voices')
        engine.setProperty('voice', voices[1].id)
        engine.setProperty('rate', 160)
        engine.say(audio)
        engine.runAndWait()
    except Exception as e:
        print(f"Speech error: {e}")

def stop_speech():
    """Stop speech - placeholder"""
    print("[STOP REQUESTED]")

def is_speaking():
    """Check if speaking"""
    return False
