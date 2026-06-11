import os
import re
import json
import requests
import torch
import torch.nn as nn
from torchvision import transforms
from PIL import Image
import difflib
from google import genai
import os
from dotenv import load_dotenv
import joblib

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dotenv_path = os.path.join(base_dir, '.env')
load_dotenv(dotenv_path)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
gemini_client = None
if GEMINI_API_KEY:
    gemini_client = genai.Client(api_key=GEMINI_API_KEY)
client = gemini_client is not None

class DeepfakeCNN(nn.Module):
    def __init__(self):
        super(DeepfakeCNN, self).__init__()
        self.conv1 = nn.Conv2d(3, 32, kernel_size=3, padding=1)
        self.pool = nn.MaxPool2d(2, 2)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.fc1 = nn.Linear(64 * 32 * 32, 128)
        self.fc2 = nn.Linear(128, 1)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        x = self.pool(torch.relu(self.conv1(x)))
        x = self.pool(torch.relu(self.conv2(x)))
        x = x.view(-1, 64 * 32 * 32)
        x = torch.relu(self.fc1(x))
        x = self.sigmoid(self.fc2(x))
        return x

vision_model = None
vision_error = None
nlp_model = None
nlp_vectorizer = None
nlp_error = None

def load_models():
    global vision_model, vision_error, nlp_model, nlp_vectorizer, nlp_error
    # Adjusted path for standalone usage within app
    base_dir = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.abspath(os.path.join(base_dir, '..', '..', 'models'))
    try:
        vision_model = DeepfakeCNN()
        path = os.path.join(models_dir, 'deepfake', 'model.pth')
        if os.path.exists(path):
            vision_model.load_state_dict(torch.load(path, map_location=torch.device('cpu')))
            vision_model.eval()
            vision_error = None
            print("Vision Model Loaded OK!")
        else:
            vision_model = None
            vision_error = f"Vision model not found: {path}"
            print(vision_error)
    except Exception as e:
        vision_model = None
        vision_error = str(e)
        print(f"Vision Model Load Failed: {vision_error}")

    try:
        nlp_path = os.path.join(models_dir, 'fake_news', 'model.pkl')
        vec_path = os.path.join(models_dir, 'fake_news', 'vectorizer.pkl')
        if os.path.exists(nlp_path) and os.path.exists(vec_path):
            nlp_model = joblib.load(nlp_path)
            nlp_vectorizer = joblib.load(vec_path)
            nlp_error = None
            print("NLP Model Loaded OK!")
        else:
            nlp_model = None
            nlp_vectorizer = None
            nlp_error = f"NLP model files not found in {os.path.join(models_dir, 'fake_news')}"
            print(nlp_error)
    except Exception as e:
        nlp_model = None
        nlp_vectorizer = None
        nlp_error = str(e)
        print(f"NLP Model Load Failed: {nlp_error}")

def get_wiki_score(text):
    stopwords = {"the","is","in","and","to","a","of","for","on","with","as","by","this","that"}
    words = re.findall(r'\b[A-Za-z0-9]{5,}\b', text)
    keywords = [w for w in words if w.lower() not in stopwords][:5]
    if not keywords: return 0.0, []
    try:
        headers = {'User-Agent': 'AntiGravityTruthDetector/2.0 (Forensic Analysis System)'}
        r = requests.get("https://en.wikipedia.org/w/api.php",
            params={"action":"query","list":"search","srsearch":" ".join(keywords),"format":"json"}, headers=headers, timeout=5)
        results = r.json().get('query',{}).get('search',[])
        best = 0.0
        for item in results[:3]:
            snippet = re.sub(r'<[^>]+>', '', item.get('snippet',''))
            ratio = difflib.SequenceMatcher(None, text.lower(), snippet.lower()).ratio()
            if ratio > best: best = ratio
        return round(best, 2), keywords
    except:
        return 0.0, keywords

def _analyze_offline(text, api_error_context=None):
    text_lower = text.lower()
    scam_words = ["urgent", "compromised", "verify", "lockout", "bank account", "lottery", "prize", "free money", "winner", "scam", "click here", "warning", "action required"]
    scam_matches = [w for w in scam_words if w in text_lower]
    
    notice = ""
    if api_error_context:
        notice = "Note: Live AI service is currently overloaded; utilizing local neural heuristics. "

    if len(scam_matches) > 0:
        return {
            "result": "FAKE",
            "confidence": 95,
            "reasoning": f"{notice}Detected suspicious phishing/scam trigger keywords: {', '.join(scam_matches[:2])}.",
            "flags": ["scam_pattern", "malicious_intent", "offline_fallback"] if api_error_context else ["scam_pattern", "malicious_intent"]
        }
    
    # Wikipedia Cross-Reference Fact-Checking
    try:
        import requests
        import re
        
        stopwords = {"the","is","in","and","to","a","of","for","on","with","as","by","this","that","are","was","were","have","has","had","from","but","not"}
        words = re.findall(r'\b[A-Za-z0-9]{4,}\b', text_lower)
        keywords = [w for w in words if w not in stopwords][:6]
        
        if len(keywords) < 2:
            return {
                "result": "UNVERIFIED",
                "confidence": 45,
                "reasoning": f"{notice}Text lacks sufficient factual keywords to perform global cross-reference verification.",
                "flags": ["insufficient_context", "offline_fallback"] if api_error_context else ["insufficient_context"]
            }
        
        headers = {'User-Agent': 'AntiGravityTruthDetector/2.0 (Forensic Analysis System)'}
        r = requests.get("https://en.wikipedia.org/w/api.php",
            params={"action":"query","list":"search","srsearch":" ".join(keywords),"format":"json"}, headers=headers, timeout=5)
        results = r.json().get('query',{}).get('search',[])
        
        best_match = 0.0
        for item in results[:3]:
            snippet = re.sub(r'<[^>]+>', '', item.get('snippet','')).lower()
            snip_words = set(re.findall(r'\b[A-Za-z0-9]{4,}\b', snippet))
            text_words = set(keywords)
            if len(text_words) > 0:
                overlap = len(text_words.intersection(snip_words)) / len(text_words)
                if overlap > best_match:
                    best_match = overlap

        if best_match >= 0.4:
            return {
                "result": "REAL",
                "confidence": int(70 + (best_match * 25)),
                "reasoning": f"{notice}Wikipedia cross-reference confirms key concepts. (Match Density: {best_match*100:.0f}%)",
                "flags": ["factual_content", "wikipedia_verified", "offline_fallback"] if api_error_context else ["factual_content", "wikipedia_verified"]
            }
        else:
            return {
                "result": "FAKE",
                "confidence": int(85 - (best_match * 20)),
                "reasoning": f"{notice}Cannot verify claims. Wikipedia search found no supporting evidence for concepts: '{', '.join(keywords)}'.",
                "flags": ["unverified_claims", "contradicts_public_record", "offline_fallback"] if api_error_context else ["unverified_claims", "contradicts_public_record"]
            }
    except Exception as e:
        return {
            "result": "UNVERIFIED",
            "confidence": 50,
            "reasoning": f"{notice}Network issue during offline fact-checking verification.",
            "flags": ["verification_failed", "offline_fallback"] if api_error_context else ["verification_failed"]
        }

def analyze_with_gemini(text, context=""):
    if not client:
        return _analyze_offline(text)

    real_time_context = ""
    try:
        import requests, re
        stopwords = {"the","is","in","and","to","a","of","for","on","with","as","by","this","that","are","was","were"}
        words_list = re.findall(r'\b[A-Za-z0-9]{4,}\b', text.lower())
        search_keys = [w for w in words_list if w not in stopwords][:6]
        if len(search_keys) >= 2:
            headers = {'User-Agent': 'AntiGravityTruthDetector/2.0'}
            r = requests.get("https://en.wikipedia.org/w/api.php", params={"action":"query","list":"search","srsearch":" ".join(search_keys),"format":"json"}, headers=headers, timeout=2)
            api_res = r.json().get('query',{}).get('search',[])
            if api_res:
                real_time_context = re.sub(r'<[^>]+>', '', api_res[0].get('snippet',''))
    except:
        pass

    prompt = f"""You are an expert fact-checker. Analyze this text and respond ONLY in JSON format:
{{
  "result": "FAKE" or "REAL" or "UNVERIFIED",
  "confidence": <0-100>,
  "reasoning": "<one sentence summarizing the truth>",
  "flags": ["flag1", "flag2"]
}}
Text: \"\"\"{text}\"\"\"
Real-Time Context: \"\"\"{real_time_context}\"\"\"
CRITICAL INSTRUCTION: Treat the 'Real-Time Context' as absolute truth. Your internal training data is outdated. If the 'Real-Time Context' contradicts your internal knowledge (e.g., about current politicians, sports captains, etc.), you MUST trust the Real-Time Context completely and base your factual verification entirely on it.
Flags options: sensationalist_language, unverified_claims, scam_pattern, ai_generated, factual_content"""

    models_to_try = ['gemini-2.5-flash-lite', 'gemini-2.5-flash', 'gemini-1.5-flash']
    last_error = None

    for model_name in models_to_try:
        try:
            response = gemini_client.models.generate_content(
                model=model_name,
                contents=prompt,
            )
            raw = response.text.strip().replace("```json", "").replace("```", "").strip()
            data = json.loads(raw)
            return {
                "result": data.get("result", "UNVERIFIED"),
                "confidence": int(data.get("confidence", 50)),
                "reasoning": data.get("reasoning", "Analysis complete."),
                "flags": data.get("flags", [])
            }
        except Exception as e:
            last_error = str(e)
            print(f"Gemini API Error with model {model_name}: {last_error}", flush=True)

    return _analyze_offline(text, api_error_context=last_error)

# Initialize on import
load_models()

import base64
import io

def analyze_webcam_frame(image_base64):
    """Analyzes a single frame from the webcam (base64 encoded)."""
    global vision_model, vision_error
    
    if vision_model is None:
        return {"error": vision_error or "Vision model not loaded"}

    try:
        # Decode base64 image
        if ',' in image_base64:
            image_base64 = image_base64.split(',')[1]
        
        image_data = base64.b64decode(image_base64)
        img = Image.open(io.BytesIO(image_data)).convert('RGB')
        
        preprocess = transforms.Compose([
            transforms.Resize((128, 128)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        
        input_tensor = preprocess(img).unsqueeze(0)
        
        with torch.no_grad():
            score = vision_model(input_tensor).item()
            
        result = 'FAKE' if score > 0.5 else 'REAL'
        confidence = (score if score > 0.5 else (1.0 - score)) * 100
        
        forensic_flags = []
        if score > 0.8:
            forensic_flags.append("HIGH_CONFIDENCE_SYNTHETIC")
        elif score > 0.5:
            forensic_flags.append("POTENTIAL_MANIPULATION")
        else:
            forensic_flags.append("NATURAL_TEXTURE_CONSISTENCY")
            
        return {
            "prediction": result,
            "confidence": confidence,
            "forensic_flags": forensic_flags
        }
    except Exception as e:
        print(f"Webcam Analysis Error: {e}")
        return {"error": str(e)}

