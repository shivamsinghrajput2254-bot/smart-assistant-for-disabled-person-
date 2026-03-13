import tkinter as tk
import pyttsx3
import queue
import threading

speech_queue = queue.Queue()
is_speaking = False

def speak_text(text):
    """Speak in separate thread"""
    global is_speaking
    try:
        print(f"[SPEAKING]: {text}")
        is_speaking = True
        
        # Create fresh engine
        engine = pyttsx3.init('sapi5')
        voices = engine.getProperty('voices')
        engine.setProperty('voice', voices[1].id)
        engine.setProperty('rate', 160)
        
        engine.say(text)
        engine.runAndWait()
        engine.stop()
        del engine
        
        is_speaking = False
        print("Done speaking!")
    except Exception as e:
        print(f"Error: {e}")
        is_speaking = False

def process_speech():
    global is_speaking
    try:
        if not is_speaking and not speech_queue.empty():
            text = speech_queue.get_nowait()
            # Speak in separate thread
            threading.Thread(target=speak_text, args=(text,), daemon=True).start()
    except queue.Empty:
        pass
    except Exception as e:
        print(f"Error: {e}")
    
    root.after(100, process_speech)

root = tk.Tk()
root.title("Test")
root.geometry("300x200")

# Add test button
counter = 0
def test_speak():
    global counter
    counter += 1
    print(f"Button clicked! #{counter}")
    speech_queue.put(f"Hello, this is test number {counter}")

btn = tk.Button(root, text="Test Speech", command=test_speak)
btn.pack(pady=50)

root.after(100, process_speech)
root.mainloop()
