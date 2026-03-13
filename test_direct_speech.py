import pyttsx3

print("Direct pyttsx3 test...")
engine = pyttsx3.init('sapi5')
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)
engine.setProperty('rate', 160)
engine.say("Hello, this is a direct test")
engine.runAndWait()
print("Done!")
