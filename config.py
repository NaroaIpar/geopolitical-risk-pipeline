# config.py
import os
from dotenv import load_dotenv

# This magical line finds your .env file and loads the secrets into memory!
load_dotenv() 

# Now, os.getenv will successfully find your API key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Event taxonomy and their corresponding keywords for deterministic triage
EVENT_KEYWORDS = {
    "Hormuz Closure": [
        "Hormuz", "Strait of Hormuz", "mine", "naval mine", "mining",
        "tanker attack", "vessel attack", "ship attack", "shipping halt", 
        "transit halt", "blockade", "war risk insurance", "insurance spike", 
        "naval incident", "IRGC navy"
    ],
    "Kharg/Khark Attack or Seizure": [
        "Kharg", "Khark", "oil terminal", "export terminal", "landing", 
        "amphibious landing", "seize", "takeover", "capture", "export halt", 
        "loading stop", "offshore facilities", "loading jetty"
    ],
    "Critical Gulf Infrastructure Attacks": [
        "refinery", "oil facility", "processing plant", "gas plant", 
        "LNG terminal", "desalination", "water plant", "pipeline", 
        "pumping station", "Saudi", "UAE", "Fujairah", "Abqaiq", 
        "Ras Tanura", "drone strike", "missile strike", "sabotage"
    ],
    "Direct Entry of Saudi/UAE/Coalition Forces": [
        "coalition", "multinational force", "ground forces", 
        "troop deployment", "amphibious operation", "Saudi intervention", 
        "UAE intervention", "joint operation", "allied response", 
        "escalation", "regional war"
    ],
    "Red Sea / Bab el-Mandeb Escalation": [
        "Houthis", "Houthi attacks", "Red Sea", "Bab el-Mandeb", 
        "merchant vessels", "cargo ships", "shipping reroute", 
        "diversion", "naval escort", "convoy"
    ]
}