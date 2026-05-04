from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
import re
from datetime import datetime

app = Flask(__name__, static_folder='frontend')
CORS(app)

# Load agriculture data
DATA_PATH = os.path.join(os.path.dirname(__file__), 'data', 'agriculture_data.json')
with open(DATA_PATH, 'r', encoding='utf-8') as f:
    AGRI_DATA = json.load(f)

# Session store for conversation context
sessions = {}

# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# INTENT RECOGNITION
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

INTENTS = {
    "greeting": ["hello", "hi", "namaste", "namaskar", "hey", "good morning", "good evening", "sat sri akal", "jai ram ji ki"],
    "fertilizer": ["fertilizer", "khad", "urea", "dap", "npk", "potash", "manure", "nutrition", "nutrient", "deficiency", "compost", "vermicompost", "khad daalna", "fertiliser"],
    "pest": ["insect", "kira", "pest", "bug", "aphid", "mahu", "borer", "worm", "fly", "beetle", "grasshopper", "locust", "mite", "whitefly", "bollworm", "armyworm", "thrips", "kide", "kide maar", "kirde"],
    "disease": ["disease", "bimari", "rog", "rust", "blight", "wilt", "spot", "mildew", "smut", "virus", "fungus", "infection", "rot", "yellow", "pila", "peela", "curl", "murjha", "sukh"],
    "season": ["season", "rabi", "kharif", "zaid", "winter", "monsoon", "summer", "sowing", "harvest", "when to sow", "kab lagayein", "mausam"],
    "crop_info": ["tell me about", "what is", "information about", "details", "guide", "how to grow", "kaise ugayein"],
    "recommendation": ["suggest", "recommend", "advise", "best", "which", "kya karein", "kya lagayein", "batao", "bataiye"],
    "yellow_leaves": ["yellow", "pila", "peela", "yellowing", "pili patti", "pale", "chlorosis"],
    "help": ["help", "what can you do", "features", "menu", "option", "madad"],
    "thanks": ["thank", "thanks", "dhanyawad", "shukriya", "theek hai", "ok", "okay"],
}

CROP_ALIASES = {
    "gehu": "wheat", "gehun": "wheat",
    "chawal": "rice", "dhan": "rice",
    "makka": "maize", "makki": "maize",
    "sarson": "mustard",
    "kapas": "cotton",
    "ganna": "sugarcane",
    "soyabean": "soybean",
    "moongfali": "groundnut",
    "jau": "barley",
    "masoor": "lentil",
    "chana": "chickpea", "gram": "chickpea",
    "arhar": "pigeon_pea", "tur": "pigeon_pea",
    "aaloo": "potato", "aloo": "potato",
    "tamatar": "tomato",
    "pyaz": "onion",
    "lahsun": "garlic",
    "baingan": "brinjal",
    "patta gobhi": "cabbage",
    "phool gobhi": "cauliflower", "cauliflower": "cauliflower",
    "palak": "spinach",
    "gajar": "carrot",
    "mooli": "radish",
    "aam": "mango",
    "kela": "banana",
    "seb": "apple",
    "angoor": "grapes",
    "tarbooz": "watermelon",
    "kharbooza": "muskmelon",
    "papita": "papaya",
}

PEST_ALIASES = {
    "mahu": "aphids",
    "chhota kira": "aphids",
    "safed makhi": "whitefly",
    "tana borer": "stem_borers",
    "ghunda": "bollworm",
    "lal kira": "mites",
}


def get_season_from_month():
    month = datetime.now().strftime("%B").lower()
    for season, data in AGRI_DATA["seasonal_calendar"].items():
        if month in data["sowing_months"] or month in data["harvest_months"]:
            return season, month
    return "kharif", month


def detect_intent(text):
    text_lower = text.lower()
    detected = []
    for intent, keywords in INTENTS.items():
        for kw in keywords:
            if kw in text_lower:
                detected.append(intent)
                break
    return detected if detected else ["unknown"]


def extract_crop(text):
    text_lower = text.lower()
    # Check aliases first
    for alias, crop in CROP_ALIASES.items():
        if alias in text_lower:
            return crop
    # Check direct crop names
    for crop_key in AGRI_DATA["crops"]:
        if crop_key in text_lower or AGRI_DATA["crops"][crop_key]["name"].lower() in text_lower:
            return crop_key
    return None


def extract_pest(text):
    text_lower = text.lower()
    for alias, pest in PEST_ALIASES.items():
        if alias in text_lower:
            return pest
    for pest_key in AGRI_DATA["pests"]:
        if pest_key in text_lower or AGRI_DATA["pests"][pest_key]["name"].lower() in text_lower:
            return pest_key
    return None


def extract_disease(text):
    text_lower = text.lower()
    for disease_key in AGRI_DATA["diseases"]:
        disease = AGRI_DATA["diseases"][disease_key]
        if disease_key in text_lower or disease["name"].lower() in text_lower:
            return disease_key
    # special symptom keywords
    if any(word in text_lower for word in ["yellow", "pila", "peela", "pale"]):
        return "yellow_leaves"
    if any(word in text_lower for word in ["curl", "murha"]):
        return "leaf_curl"
    if any(word in text_lower for word in ["powder", "white coat", "safed chhoond"]):
        return "powdery_mildew"
    return None


def to_plain_english(text):
    replacements = {
        "â€¢": "-",
        "•": "-",
        "â€”": "-",
        "—": "-",
        "â€“": "-",
        "–": "-",
        "â†’": "->",
        "→": "->",
        "âš ï¸": "Warning:",
        "⚠️": "Warning:",
        "ðŸŒ¾": "",
        "ðŸŒ±": "",
        "ðŸ’Š": "",
        "ðŸ›": "",
        "ðŸ‚": "",
        "ðŸ“…": "",
        "ðŸ“ˆ": "",
        "ðŸŒ¿": "",
        "ðŸ§ª": "",
        "ðŸ”": "",
        "ðŸ’¡": "",
        "ðŸ¤”": "",
        "ðŸ™": "",
        "ðŸŒ¡ï¸": "",
        "ðŸŒ§ï¸": "",
        "â˜€ï¸": "",
        "â±": "",
        "ðŸ’§": "",
        "ðŸ“¦": "",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\*(.*?)\*", r"\1", text)
    text = text.replace("Namaste!", "Hello!")
    text = text.replace("Namaste", "Hello")
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" {2,}", " ", text)
    return text.strip()


# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# RESPONSE GENERATORS
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def respond_greeting():
    return {
        "text": (
            "ðŸŒ¾ *Namaste! Welcome to Kisan AI â€” Your Smart Agriculture Assistant!*\n\n"
            "I can help you with:\n"
            "â€¢ ðŸ’Š **Fertilizer recommendations** for your crop\n"
            "â€¢ ðŸ› **Pest identification & treatment**\n"
            "â€¢ ðŸ‚ **Disease diagnosis & control**\n"
            "â€¢ ðŸ“… **Seasonal crop guidance**\n"
            "â€¢ ðŸŒ± **General crop information**\n\n"
            "Just tell me your crop name and your problem. For example:\n"
            "*\"My wheat crop has yellow leaves\"* or\n"
            "*\"Best fertilizer for rice in monsoon?\"*\n\n"
            "How can I help you today? ðŸ™"
        ),
        "quick_replies": ["Fertilizer for wheat", "Insect problem in tomato", "Best crop for rabi season", "Disease in potato"]
    }


def respond_help():
    return {
        "text": (
            "ðŸŒ¾ **Kisan AI â€” What I Can Do**\n\n"
            "Ask me anything like:\n"
            "1ï¸âƒ£ *\"Yellow leaves on my rice crop\"* â†’ I'll diagnose the problem\n"
            "2ï¸âƒ£ *\"Insects on mustard\"* â†’ Pest ID + treatment\n"
            "3ï¸âƒ£ *\"Best fertilizer for tomato\"* â†’ Fertilizer schedule\n"
            "4ï¸âƒ£ *\"What crops to sow in October?\"* â†’ Seasonal guide\n"
            "5ï¸âƒ£ *\"Tell me about potato farming\"* â†’ Full crop guide\n\n"
            "You can also write in Hindi! Like: *\"Gehu mein pila rog\"*"
        ),
        "quick_replies": ["Wheat fertilizer", "Rice pests", "Rabi crops list", "Potato disease"]
    }


def respond_crop_info(crop_key):
    crop = AGRI_DATA["crops"][crop_key]
    pests_list = ", ".join(p.replace("_", " ").title() for p in crop["common_pests"][:3])
    diseases_list = ", ".join(d.replace("_", " ").title() for d in crop["common_diseases"][:3])
    fertilizers = ", ".join(crop["fertilizer_schedule"].get("basal", []))

    return {
        "text": (
            f"ðŸŒ¾ **{crop['name']} â€” Complete Guide**\n\n"
            f"ðŸ“… **Season:** {crop['season'].capitalize()} ({', '.join(m.capitalize() for m in crop['months'][:3])}...)\n"
            f"ðŸŒ± **Soil:** {', '.join(crop['soil_types'])}\n"
            f"â± **Growth Period:** {crop['growth_duration']}\n"
            f"ðŸ’§ **Water Need:** {crop['water_requirement'].capitalize()}\n"
            f"ðŸ“¦ **Expected Yield:** {crop['yield_per_acre']}\n\n"
            f"ðŸ› **Common Pests:** {pests_list}\n"
            f"ðŸ‚ **Common Diseases:** {diseases_list}\n\n"
            f"ðŸ’Š **Basal Fertilizers:** {fertilizers}\n\n"
            f"ðŸ’¡ **Pro Tip:** {crop['tips']}"
        ),
        "quick_replies": [f"Fertilizer for {crop['name']}", f"Pests in {crop['name']}", f"Disease in {crop['name']}"]
    }


def respond_fertilizer(crop_key=None):
    if crop_key and crop_key in AGRI_DATA["crops"]:
        crop = AGRI_DATA["crops"][crop_key]
        basal = crop["fertilizer_schedule"].get("basal", [])
        topdress = crop["fertilizer_schedule"].get("top_dressing", [])

        details = []
        for fert_name in basal + topdress:
            fkey = fert_name.lower().replace(" ", "_").replace("-", "_")
            if fkey in AGRI_DATA["fertilizers"]:
                f = AGRI_DATA["fertilizers"][fkey]
                details.append(f"**{f['name']}** â€” {f['dosage']} â€” {f['usage']}")

        details_text = "\nâ€¢ ".join(details) if details else "DAP + Urea + Potash combination"

        return {
            "text": (
                f"ðŸ’Š **Fertilizer Guide for {crop['name']}**\n\n"
                f"ðŸŒ± **At Sowing (Basal):** {', '.join(basal)}\n"
                f"ðŸ“ˆ **After Germination (Top Dress):** {', '.join(topdress) if topdress else 'Not required'}\n\n"
                f"**Detailed Dosage:**\nâ€¢ {details_text}\n\n"
                f"ðŸŒ¿ *Organic Option:* Apply 3-4 tonnes Farmyard Manure (FYM) before sowing + Vermicompost 500 kg/acre at planting.\n\n"
                f"âš ï¸ Always do a **soil test** before heavy fertilizer use. Contact your local KVK for soil testing."
            ),
            "quick_replies": [f"Pests in {crop['name']}", f"Disease in {crop['name']}", "Tell me about DAP"]
        }
    else:
        # General fertilizer info
        return {
            "text": (
                "ðŸ’Š **Fertilizer Types â€” Quick Guide**\n\n"
                "**Chemical Fertilizers:**\n"
                "â€¢ **Urea (46% N)** â€” Nitrogen source; top dressing; 50-100 kg/acre\n"
                "â€¢ **DAP (18N:46P)** â€” Root growth; basal dose; 25-50 kg/acre\n"
                "â€¢ **Potash/MOP (60% K)** â€” Fruit quality, disease resistance; 25-50 kg/acre\n"
                "â€¢ **NPK 10:10:10** â€” Balanced; good for vegetables; 50-100 kg/acre\n\n"
                "**Organic Fertilizers:**\n"
                "â€¢ **Compost** â€” 2-4 tonnes/acre; improves soil health\n"
                "â€¢ **Vermicompost** â€” 500 kg-1 tonne/acre; rich in growth hormones\n"
                "â€¢ **FYM** â€” 4-8 tonnes/acre; applied 3-4 weeks before sowing\n\n"
                "Tell me your **crop name** for a specific fertilizer plan! ðŸŒ¾"
            ),
            "quick_replies": ["Fertilizer for wheat", "Fertilizer for rice", "Fertilizer for tomato", "Organic farming tips"]
        }


def respond_pest(pest_key=None, crop_key=None):
    if pest_key and pest_key in AGRI_DATA["pests"]:
        pest = AGRI_DATA["pests"][pest_key]
        treatment = pest["treatment"]
        chem = treatment.get("chemical", {})
        org = treatment.get("organic", {})
        prevention = "\nâ€¢ ".join(pest["prevention"][:4])
        symptoms = "\nâ€¢ ".join(pest["symptoms"][:4])

        return {
            "text": (
                f"ðŸ› **{pest['name']} â€” Treatment Guide**\n\n"
                f"**Symptoms:**\nâ€¢ {symptoms}\n\n"
                f"**ðŸ§ª Chemical Treatment:**\n"
                f"â€¢ {chem.get('name', 'N/A')} â€” {chem.get('dose', '')} ({chem.get('application', '')})\n\n"
                f"**ðŸŒ¿ Organic Treatment:**\n"
                f"â€¢ {org.get('name', 'Neem oil spray')} â€” {org.get('dose', '500ml/acre')}\n\n"
                f"**Prevention Tips:**\nâ€¢ {prevention}"
            ),
            "quick_replies": ["How to prevent aphids", "Organic pesticide list", "More pest info"]
        }
    elif crop_key and crop_key in AGRI_DATA["crops"]:
        crop = AGRI_DATA["crops"][crop_key]
        pests = crop["common_pests"]
        pest_links = []
        for p in pests[:4]:
            if p in AGRI_DATA["pests"]:
                pd = AGRI_DATA["pests"][p]
                pest_links.append(f"**{pd['name']}** â€” {pd['symptoms'][0]}")
            else:
                pest_links.append(f"**{p.replace('_',' ').title()}**")
        pest_list = "\nâ€¢ ".join(pest_links)

        return {
            "text": (
                f"ðŸ› **Common Pests in {crop['name']}**\n\n"
                f"â€¢ {pest_list}\n\n"
                f"ðŸ” Tell me which pest/symptom you see for a specific treatment!\n\n"
                f"For example: *\"Aphids on {crop['name']}\"* or *\"white insects under leaves\"*"
            ),
            "quick_replies": [f"Aphids in {crop['name']}", "Stem borer treatment", "Whitefly control"]
        }
    else:
        return {
            "text": (
                "ðŸ› **Common Pests & Treatment**\n\n"
                "â€¢ **Aphids (Mahu)** â†’ Imidacloprid spray or Neem oil\n"
                "â€¢ **Stem Borers** â†’ Chlorpyrifos or Trichogramma release\n"
                "â€¢ **Whitefly** â†’ Yellow sticky traps + Spiromesifen spray\n"
                "â€¢ **Armyworms** â†’ Spinetoram or Beauveria spray\n"
                "â€¢ **Bollworm** â†’ Bt spray or Chlorantraniliprole\n"
                "â€¢ **Thrips** â†’ Blue sticky traps + Spinosad\n"
                "â€¢ **Mites** â†’ Abamectin or Neem oil\n\n"
                "ðŸ” Tell me your **crop name + pest/symptom** for a specific treatment!\n"
                "*Example: \"Whitefly in cotton\"*"
            ),
            "quick_replies": ["Aphid treatment", "Stem borer in rice", "Bollworm in cotton", "Thrips in onion"]
        }


def respond_disease(disease_key=None, crop_key=None):
    if disease_key and disease_key in AGRI_DATA["diseases"]:
        disease = AGRI_DATA["diseases"][disease_key]
        treatment = disease.get("treatment", {})
        chem = treatment.get("chemical", {})
        org = treatment.get("organic", {})
        prevention = "\nâ€¢ ".join(disease.get("prevention", [])[:4])
        symptoms = "\nâ€¢ ".join(disease.get("symptoms", [])[:4])

        organic_line = f"â€¢ {org.get('name', 'Copper oxychloride')} â€” {org.get('dose', '')}" if org else "â€¢ Copper oxychloride 50 WP â€” 500g/acre"

        return {
            "text": (
                f"ðŸ‚ **{disease['name']} â€” Disease Guide**\n\n"
                f"**Symptoms:**\nâ€¢ {symptoms}\n\n"
                f"**ðŸ§ª Chemical Treatment:**\n"
                f"â€¢ {chem.get('name', 'Mancozeb 75 WP')} â€” {chem.get('dose', '500g/acre')} ({chem.get('application', 'foliar spray')})\n\n"
                f"**ðŸŒ¿ Organic/Biological:**\n{organic_line}\n\n"
                f"**Prevention Tips:**\nâ€¢ {prevention}"
            ),
            "quick_replies": [f"More about {disease['name']}", "Preventive spraying schedule", "Organic disease control"]
        }
    elif crop_key and crop_key in AGRI_DATA["crops"]:
        crop = AGRI_DATA["crops"][crop_key]
        diseases = crop["common_diseases"]
        d_list = []
        for d in diseases[:4]:
            if d in AGRI_DATA["diseases"]:
                dd = AGRI_DATA["diseases"][d]
                d_list.append(f"**{dd['name']}** â€” {dd['symptoms'][0]}")
            else:
                d_list.append(f"**{d.replace('_',' ').title()}**")
        d_text = "\nâ€¢ ".join(d_list)

        return {
            "text": (
                f"ðŸ‚ **Common Diseases in {crop['name']}**\n\n"
                f"â€¢ {d_text}\n\n"
                f"ðŸ” Describe your symptoms for a specific diagnosis!\n"
                f"For example: *\"Yellow spots on {crop['name']} leaves\"*"
            ),
            "quick_replies": ["Rust disease", "Blight treatment", "Yellow leaves diagnosis"]
        }
    else:
        return {
            "text": (
                "ðŸ‚ **Common Crop Diseases**\n\n"
                "â€¢ **Rust (Tikka)** â†’ Orange/yellow powdery spots â†’ Propiconazole spray\n"
                "â€¢ **Blight (Jhari)** â†’ Dark water-soaked lesions â†’ Mancozeb spray\n"
                "â€¢ **Wilt (Murjhana)** â†’ Sudden wilting â†’ Carbendazim drench\n"
                "â€¢ **Leaf Spot** â†’ Brown circular spots â†’ Chlorothalonil spray\n"
                "â€¢ **Powdery Mildew** â†’ White powder on leaves â†’ Sulfur or Tebuconazole\n"
                "â€¢ **Yellow Leaves** â†’ Multiple causes â†’ Diagnose first!\n\n"
                "ðŸ” Tell me your **crop name + symptoms** for accurate diagnosis.\n"
                "*Example: \"Yellow leaves in wheat\"*"
            ),
            "quick_replies": ["Yellow leaves in wheat", "Blight in potato", "Wilt in tomato", "White powder on leaves"]
        }


def respond_season(season_key=None):
    if not season_key:
        current_season, month = get_season_from_month()
        season_key = current_season

    if season_key in AGRI_DATA["seasonal_calendar"]:
        season = AGRI_DATA["seasonal_calendar"][season_key]
        crops_list = ", ".join(c.replace("_", " ").title() for c in season["crops"][:8])
        tips = "\nâ€¢ ".join(season["key_tips"])

        return {
            "text": (
                f"ðŸ“… **{season['name']} Season Guide**\n\n"
                f"ðŸŒ¡ï¸ **Weather:** {season['weather']}\n"
                f"ðŸŒ± **Sowing Months:** {', '.join(m.capitalize() for m in season['sowing_months'])}\n"
                f"ðŸŒ¾ **Harvest Months:** {', '.join(m.capitalize() for m in season['harvest_months'])}\n\n"
                f"**Recommended Crops:**\n{crops_list}\n\n"
                f"**Key Tips:**\nâ€¢ {tips}"
            ),
            "quick_replies": ["Rabi crops", "Kharif crops", "Zaid crops", "Crop sowing calendar"]
        }

    # List all seasons
    return {
        "text": (
            "ðŸ“… **Indian Crop Seasons**\n\n"
            "ðŸŒ¾ **Rabi (Winter Crop)**\n"
            "Sowing: October-November | Harvest: March-April\n"
            "Crops: Wheat, Mustard, Barley, Chickpea, Potato, Onion\n\n"
            "ðŸŒ§ï¸ **Kharif (Monsoon Crop)**\n"
            "Sowing: June-July | Harvest: October-November\n"
            "Crops: Rice, Maize, Cotton, Soybean, Sugarcane\n\n"
            "â˜€ï¸ **Zaid (Summer Crop)**\n"
            "Sowing: February-March | Harvest: May-June\n"
            "Crops: Watermelon, Muskmelon, Cucumber, Sunflower\n\n"
            "Which season would you like to know more about?"
        ),
        "quick_replies": ["Rabi season details", "Kharif crops list", "Zaid farming tips", "What to sow now?"]
    }


def respond_unknown(crop_key=None):
    if crop_key:
        return {
            "text": (
                f"I found your crop as **{AGRI_DATA['crops'][crop_key]['name']}** but I need a bit more detail.\n\n"
                "Please tell me:\n"
                "â€¢ What problem are you facing? (insects, disease, yellowing, low growth)\n"
                "â€¢ Which part is affected? (leaves, stem, roots, fruit)\n"
                "â€¢ Since when?\n\n"
                "*For example: \"Yellow leaves in wheat for 2 weeks\"*"
            ),
            "quick_replies": [f"Fertilizer for {AGRI_DATA['crops'][crop_key]['name']}", f"Pests in {AGRI_DATA['crops'][crop_key]['name']}", f"Disease in {AGRI_DATA['crops'][crop_key]['name']}"]
        }
    return {
        "text": (
            "ðŸ¤” I'm not sure I understood that completely.\n\n"
            "Please try:\n"
            "â€¢ **\"[Crop name] + [problem]\"** â†’ e.g., *\"wheat yellow leaves\"*\n"
            "â€¢ **\"Fertilizer for [crop]\"** â†’ e.g., *\"fertilizer for rice\"*\n"
            "â€¢ **\"Insects in [crop]\"** â†’ e.g., *\"insects in tomato\"*\n"
            "â€¢ **\"What is [disease]?\"** â†’ e.g., *\"what is rust disease?\"*\n\n"
            "I understand both English and Hindi (Roman script)! ðŸŒ¾"
        ),
        "quick_replies": ["What crops for this season?", "Fertilizer types", "Common pests", "Common diseases"]
    }


def respond_thanks():
    return {
        "text": "ðŸŒ¾ Happy to help! May your crop be healthy and your harvest be bountiful! ðŸ™\n\nFeel free to ask anything else about farming!",
        "quick_replies": ["Another question", "Season guide", "Fertilizer help", "Pest control"]
    }


# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# MAIN CHAT ENGINE
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def process_message(session_id, user_message):
    # Init session
    if session_id not in sessions:
        sessions[session_id] = {"crop": None, "history": []}

    session = sessions[session_id]
    text = user_message.strip()

    # Extract entities
    crop_key = extract_crop(text)
    pest_key = extract_pest(text)
    disease_key = extract_disease(text)
    intents = detect_intent(text)

    # Update session crop context if found
    if crop_key:
        session["crop"] = crop_key
    else:
        crop_key = session.get("crop")  # use context

    # Handle intents
    if "greeting" in intents:
        response = respond_greeting()
    elif "thanks" in intents:
        response = respond_thanks()
    elif "help" in intents:
        response = respond_help()

    elif "yellow_leaves" in intents or disease_key == "yellow_leaves":
        response = respond_disease("yellow_leaves", crop_key)

    elif pest_key:
        response = respond_pest(pest_key, crop_key)
    elif "pest" in intents:
        response = respond_pest(None, crop_key)

    elif disease_key:
        response = respond_disease(disease_key, crop_key)
    elif "disease" in intents:
        response = respond_disease(None, crop_key)

    elif "fertilizer" in intents:
        response = respond_fertilizer(crop_key)

    elif "season" in intents:
        # Detect season mentioned
        text_lower = text.lower()
        if "rabi" in text_lower or "winter" in text_lower or "sardi" in text_lower:
            response = respond_season("rabi")
        elif "kharif" in text_lower or "monsoon" in text_lower or "barish" in text_lower:
            response = respond_season("kharif")
        elif "zaid" in text_lower or "summer" in text_lower or "garmi" in text_lower:
            response = respond_season("zaid")
        else:
            response = respond_season()

    elif "crop_info" in intents and crop_key:
        response = respond_crop_info(crop_key)
    elif crop_key and len(intents) == 0 or (len(intents) == 1 and "recommendation" in intents):
        response = respond_crop_info(crop_key)

    elif "recommendation" in intents:
        response = respond_unknown(crop_key)

    else:
        response = respond_unknown(crop_key)

    response["text"] = to_plain_english(response["text"])

    # Save to history
    session["history"].append({"user": text, "bot": response["text"]})
    if len(session["history"]) > 20:
        session["history"].pop(0)

    return response


# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# API ROUTES
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

@app.route('/')
def index():
    return send_from_directory('frontend', 'index.html')


@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({"error": "No message provided"}), 400

    user_message = data.get('message', '').strip()
    session_id = data.get('session_id', 'default')

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    try:
        response = process_message(session_id, user_message)
        return jsonify({
            "response": response["text"],
            "quick_replies": response.get("quick_replies", []),
            "session_id": session_id
        })
    except Exception as e:
        return jsonify({
            "response": "âš ï¸ Sorry, I encountered an error. Please try again with your crop name and problem.",
            "quick_replies": ["Wheat problem", "Rice issue", "General farming help"],
            "session_id": session_id
        }), 200


@app.route('/crops', methods=['GET'])
def get_crops():
    crops = {k: v["name"] for k, v in AGRI_DATA["crops"].items()}
    return jsonify(crops)


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "service": "Kisan AI Chatbot"})


if __name__ == '__main__':
    port = int(os.environ.get("PORT", "5001"))
    print(f"Kisan AI Chatbot starting on http://localhost:{port}")
    app.run(debug=False, host='0.0.0.0', port=port)
