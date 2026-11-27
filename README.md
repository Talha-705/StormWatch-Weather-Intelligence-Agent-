# ⛈️ StormWatch – Weather Intelligence Agent

An AI-powered Weather Analysis and Storm Prediction Agent built using Python, Streamlit, LangChain Deep Agents, and live weather APIs.

StormWatch provides real-time weather updates, rainfall forecasts, and storm risk analysis for cities around the world. It also generates downloadable PDF weather reports for news feeds and further analysis.
## 🖥️ Application Preview

![StormWatch Dashboard](screenshots/stormwatch-dashboard.png)

## 🚀 Features

- 🌍 Live weather updates for cities worldwide.
- 🌡️ Real-time temperature and humidity information.
- 💨 Wind speed monitoring (km/h).
- 🌧️ Rainfall analysis (mm).
- ⛈️ Upcoming rainfall and storm risk analysis.
- 🤖 AI-powered conversational weather assistant.
- 📄 Automatic PDF weather report generation.
- 📚 Saved report history.
- 🗑️ Delete individual reports or clear report history.
- 💬 New chat functionality.

## 🛠️ Technologies Used

- Python
- Streamlit
- LangChain
- LangChain Deep Agents
- Live Weather APIs
- UV Package Manager
- PDF Generation

## 📂 Project Structure

```text
StormWatch-Weather-Intelligence-Agent/
│
├── app.py
├── weather_agent.py
├── pyproject.toml
├── README.md
├── .gitignore
│
├── src/
│   └── weather_storm_agent/
│
└── ai_weather_analyst/
    └── reports/
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Talha-705/StormWatch-Weather-Intelligence-Agent-.git
```

### 2. Open the project folder

```bash
cd StormWatch-Weather-Intelligence-Agent-
```

### 3. Install dependencies using UV

```bash
uv sync
```

### 4. Configure environment variables

Create a `.env` file and add the required API keys used by the weather agent.

Never share your API keys publicly.

### 5. Run the application

```bash
uv run streamlit run app.py
```

## 🌦️ How It Works

1. Enter a city name or weather-related question.
2. The AI agent checks live weather information.
3. It analyzes rainfall, wind conditions, and potential storm risks.
4. The agent generates a detailed weather analysis.
5. Download the generated PDF report directly from the application.

## ⚠️ Disclaimer

Weather and storm analysis is provided for informational purposes only. Always follow official meteorological warnings and emergency instructions.

## 👨‍💻 Developer

**Muhammad Talha**

GitHub: [Talha-705](https://github.com/Talha-705)

---

⭐ If you find this project useful, consider giving it a star!
