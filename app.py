"""
Speech to Text Converter - Flask Backend
------------------------------------------
Serves a web page that records audio from the microphone (server-side)
and transcribes it using the SpeechRecognition library.

Install dependencies:
    pip install flask SpeechRecognition sounddevice scipy numpy
"""

from flask import Flask, render_template, jsonify
import speech_recognition as sr
import sounddevice as sd
from scipy.io.wavfile import write
import numpy as np

app = Flask(__name__)

SAMPLE_RATE = 44100
DURATION = 5


def record_audio(filename="temp_recording.wav", duration=DURATION):
    audio_data = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype=np.int16
    )
    sd.wait()
    write(filename, SAMPLE_RATE, audio_data)
    return filename


def transcribe_audio(filename):
    recognizer = sr.Recognizer()
    with sr.AudioFile(filename) as source:
        audio = recognizer.record(source)
    try:
        return recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        return "Could not understand the audio."
    except sr.RequestError as e:
        return f"Could not request results from the speech recognition service; {e}"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/record", methods=["POST"])
def record():
    audio_file = record_audio()
    result = transcribe_audio(audio_file)
    return jsonify({"text": result})


if __name__ == "__main__":
    app.run(debug=True)