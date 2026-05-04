# 🌾 Kisan AI — Smart Agriculture Chatbot

An intelligent agriculture chatbot that helps Indian farmers with fertilizer recommendations, pest identification, disease diagnosis, and seasonal crop guidance.

---

## 📁 Project Structure

```
agri_bot/
├── app.py                  ← Flask backend (main server)
├── requirements.txt        ← Python dependencies
├── data/
│   └── agriculture_data.json  ← Full agriculture dataset
├── frontend/
│   └── index.html          ← Web chat interface
└── README.md
```

---

## ⚙️ Setup & Run

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the server

```bash
python app.py
```

### 3. Open the chatbot

Visit: **http://localhost:5000**

---

## 🧠 Features

| Feature | Description |
|---|---|
| 🌾 Crop Database | 28+ crops with full profiles |
| 💊 Fertilizer Guide | Chemical + organic recommendations |
| 🐛 Pest Control | 8+ pests with treatment schedules |
| 🍂 Disease Diagnosis | 8+ diseases with symptoms & cure |
| 📅 Seasonal Calendar | Rabi, Kharif, Zaid guidance |
| 🔁 Context Memory | Remembers crop across conversation |
| 🇮🇳 Hindi Support | Hindi (Roman script) keywords |
| ⚡ Quick Replies | Tap-to-ask suggestion chips |

---

## 💬 Sample Queries

```
"My wheat crop leaves are yellow, what should I do?"
"Best fertilizer for rice in monsoon?"
"How to remove insects from tomato plants?"
"Suggest pesticide for aphids in mustard"
"What crops to sow in October?"
"Tell me about potato farming"
"Gehu mein pila rog" (Hindi: yellow disease in wheat)
"Sarson mein mahu" (Hindi: aphids in mustard)
```

---

## 🔌 API Reference

### POST /chat
```json
Request:  { "message": "yellow leaves wheat", "session_id": "user123" }
Response: { "response": "...", "quick_replies": [...], "session_id": "user123" }
```

### GET /crops — List all supported crops
### GET /health — Server health check

---

## 🌾 Supported Crops

**Field Crops:** Wheat, Rice, Maize, Barley, Mustard, Cotton, Sugarcane, Soybean, Groundnut

**Pulses:** Lentil, Chickpea, Pigeon Pea

**Vegetables:** Potato, Tomato, Onion, Garlic, Brinjal, Cabbage, Cauliflower, Spinach, Carrot, Radish

**Fruits:** Mango, Banana, Apple, Grapes, Watermelon, Muskmelon, Papaya
