import sys
import subprocess
import pyttsx3
import os
import platform  

class VoiceMapper:
    def __init__(self):
        print(f"Initializing pyttsx3 Config for {platform.system()}...")
        temp_engine = pyttsx3.init()
        self.base_rate = temp_engine.getProperty('rate')
        self.base_volume = temp_engine.getProperty('volume')
        
        self.profiles = {
            "EXCITEMENT":  {"r": 5,  "v": 0.4}, "JOY":         {"r": 5,  "v": 0.3},
            "AMUSEMENT":   {"r": 5,  "v": 0.4}, "OPTIMISM":    {"r": 5,  "v": 0.1},
            "SURPRISE":    {"r": 5,  "v": 0.5},
            "ADMIRATION":  {"r": -10, "v": 0.2}, "GRATITUDE":   {"r": -5,  "v": 0.1},
            "CARING":      {"r": -10, "v": -0.1},"LOVE":        {"r": -10, "v": -0.1},
            "APPROVAL":    {"r": 0,   "v": 0.0}, "DESIRE":      {"r": -10, "v": -0.1},
            "PRIDE":       {"r": -5,  "v": 0.1}, "RELIEF":      {"r": -20, "v": -0.2},
            "ANGER":       {"r": 15,  "v": 0.4}, "ANNOYANCE":   {"r": 10,  "v": 0.2},
            "DISAPPROVAL": {"r": 5,   "v": 0.1}, "DISGUST":     {"r": -10, "v": 0.1},
            "FEAR":        {"r": 10,  "v": -0.3},"NERVOUSNESS": {"r": 15,  "v": -0.1},
            "EMBARRASSMENT":{"r": 5,"v": -0.2},"CONFUSION":   {"r": -5,  "v": 0.0},
            "CURIOSITY":   {"r": 5,   "v": 0.0}, "REALIZATION": {"r": -5,  "v": 0.1},
            "SADNESS":     {"r": -25, "v": -0.3},"GRIEF":       {"r": -35, "v": -0.4},
            "REMORSE":     {"r": -20, "v": -0.3},"DISAPPOINTMENT":{"r":-15, "v": -0.2},
            "NEUTRAL":     {"r": 0,   "v": 0.0}
        }

    def generate(self, text, emotion, intensity, filename):
        prof = self.profiles.get(emotion, self.profiles["NEUTRAL"])
        
        # --- THE NON-LINEAR INTENSITY AMPLIFIER ---
        amp = 1.0
        if intensity >= 0.60:
            amp = 1.8 
        elif intensity <= 0.35:
            amp = 0.5 
            
        rate = self.base_rate + int(prof["r"] * intensity * amp)
        vol = max(0.0, min(1.0, self.base_volume + (prof["v"] * intensity * amp)))

        print(f"[{emotion} | Intensity: {intensity:.3f}] -> Rate: {rate}, Vol: {vol:.2f}")

        # --- CROSS-PLATFORM ROUTING ---
        is_mac = platform.system() == "Darwin"
        
        # If Mac, tell the script to save an AIFF first. Otherwise, just save the WAV.
        target_file = filename.replace(".wav", ".aiff") if is_mac else filename

        # We keep the subprocess for BOTH platforms because it makes web servers much more stable
        script = f"""
import pyttsx3
import sys
import time

e = pyttsx3.init()
e.setProperty('rate', {rate})
e.setProperty('volume', {vol})
e.save_to_file(sys.argv[1], sys.argv[2])
e.runAndWait()

time.sleep(1.5)
        """
        
        # Run the isolated generation script
        subprocess.run([sys.executable, "-c", script, text, target_file])

        # --- MAC ONLY: Convert AIFF to Web-friendly WAV ---
        if is_mac:
            print("Mac detected: Converting Apple Audio to Web Audio...")
            subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16", target_file, filename])
            
            # Clean up the temp Apple file
            if os.path.exists(target_file):
                os.remove(target_file)

        return rate, vol