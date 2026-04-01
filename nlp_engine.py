import os
import nltk
from transformers import pipeline
from nltk.sentiment.vader import SentimentIntensityAnalyzer


os.environ["TOKENIZERS_PARALLELISM"] = "false"

nltk.download('vader_lexicon', quiet=True)

class EmpathyEngine:
    def __init__(self):
        print("Loading NLP Models (This might take a moment)...")
        self.emotion_classifier = pipeline(
            task="text-classification", 
            model="SamLowe/roberta-base-go_emotions", 
            top_k=1
        )
        self.intensity_analyzer = SentimentIntensityAnalyzer()

    def analyze(self, text):
        """Analyzes text and returns the emotion, raw intensity, and intensity category."""
        hf_result = self.emotion_classifier(text)[0][0]
        emotion = hf_result['label'].upper()
        
        raw_intensity = abs(self.intensity_analyzer.polarity_scores(text)['compound'])
        
        if raw_intensity > 0.75:
            intensity_level = "HIGH"
        elif raw_intensity > 0.40:
            intensity_level = "MEDIUM"
        else:
            intensity_level = "LOW"

        return emotion, raw_intensity, intensity_level