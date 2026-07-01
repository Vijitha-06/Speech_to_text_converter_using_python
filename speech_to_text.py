"""
Speech to Text Converter (with GUI)
------------------------------------
Records audio from your microphone and converts it to text using the
SpeechRecognition library (Google Web Speech API by default).

Install dependencies:
    pip install SpeechRecognition sounddevice scipy numpy
"""

import tkinter as tk
from tkinter import scrolledtext
import threading

import speech_recognition as sr
import sounddevice as sd
from scipy.io.wavfile import write
import numpy as np

SAMPLE_RATE = 44100  # standard audio quality
DURATION = 5          # seconds to record


def record_audio(filename="temp_recording.wav", duration=DURATION):
    """Record audio from the microphone and save it as a WAV file."""
    audio_data = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype=np.int16
    )
    sd.wait()  # wait until recording is finished
    write(filename, SAMPLE_RATE, audio_data)
    return filename


def transcribe_audio(filename):
    """Convert speech from a WAV file to text."""
    recognizer = sr.Recognizer()

    with sr.AudioFile(filename) as source:
        audio = recognizer.record(source)

    try:
        text = recognizer.recognize_google(audio)
        return text
    except sr.UnknownValueError:
        return "Could not understand the audio."
    except sr.RequestError as e:
        return f"Could not request results from the speech recognition service; {e}"


class SpeechToTextApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Speech to Text Converter")
        self.root.geometry("500x400")
        self.root.resizable(False, False)

        title_label = tk.Label(
            root, text="🎤 Speech to Text Converter",
            font=("Segoe UI", 16, "bold")
        )
        title_label.pack(pady=15)

        self.status_label = tk.Label(
            root, text="Press the button and speak for 5 seconds",
            font=("Segoe UI", 10), fg="gray"
        )
        self.status_label.pack(pady=5)

        self.record_button = tk.Button(
            root, text="🎙️ Start Recording", font=("Segoe UI", 12),
            bg="#4CAF50", fg="white", padx=20, pady=10,
            command=self.start_recording_thread
        )
        self.record_button.pack(pady=15)

        self.result_box = scrolledtext.ScrolledText(
            root, wrap=tk.WORD, font=("Segoe UI", 11), height=10, width=50
        )
        self.result_box.pack(padx=20, pady=10)

    def start_recording_thread(self):
        # Run recording/transcription in a separate thread so the GUI doesn't freeze
        thread = threading.Thread(target=self.process_recording)
        thread.start()

    def process_recording(self):
        self.record_button.config(state="disabled")
        self.status_label.config(text="Recording... speak now!", fg="red")
        self.result_box.delete("1.0", tk.END)

        audio_file = record_audio()

        self.status_label.config(text="Transcribing...", fg="orange")
        result = transcribe_audio(audio_file)

        self.result_box.insert(tk.END, result)
        self.status_label.config(text="Done. Press the button to record again.", fg="green")
        self.record_button.config(state="normal")


if __name__ == "__main__":
    root = tk.Tk()
    app = SpeechToTextApp(root)
    root.mainloop()