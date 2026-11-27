
import os
import requests

from datetime import datetime
from dotenv import load_dotenv

from langchain.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from deepagents import create_deep_agent

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet


load_dotenv()

# ==========================================
# TOOL 1: FIND CITY LOCATION
# ==========================================

@tool
def get_city_location(city: str) -> str:
    """Find the latitude and longitude of a city anywhere in the world."""

    url = "https://geocoding-api.open-meteo.com/v1/search"

    response = requests.get(
        url,
        params={
            "name": city,
            "count": 1,
            "language": "en"
        },
        timeout=20
    )

    response.raise_for_status()
    data = response.json()

    if not data.get("results"):
        return f"City not found: {city}"

    place = data["results"][0]

    return (
        f"City: {place['name']}\n"
        f"Country: {place.get('country', 'Unknown')}\n"
        f"Latitude: {place['latitude']}\n"
        f"Longitude: {place['longitude']}\n"
        f"Timezone: {place.get('timezone', 'Unknown')}"
    )


# ==========================================
# TOOL 2: GET LIVE WEATHER AND FORECAST
# ==========================================

@tool
def get_live_weather(latitude: float, longitude: float) -> str:
    """Get current weather and next 24 hours hourly
    forecast including rain, wind and storm indicators."""

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,

        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "precipitation,"
            "rain,"
            "showers,"
            "weather_code,"
            "cloud_cover,"
            "pressure_msl,"
            "wind_speed_10m,"
            "wind_gusts_10m"
        ),

        "hourly": (
            "temperature_2m,"
            "precipitation_probability,"
            "precipitation,"
            "rain,"
            "showers,"
            "weather_code,"
            "cloud_cover,"
            "wind_speed_10m,"
            "wind_gusts_10m,"
            "cape,"
            "lifted_index"
        ),

        "forecast_hours": 24,
        "timezone": "auto"
    }

    response = requests.get(
        url,
        params=params,
        timeout=30
    )

    response.raise_for_status()
    data = response.json()

    current = data["current"]
    hourly = data["hourly"]

    result = []

    result.append("CURRENT WEATHER CONDITIONS")

    for key, value in current.items():
        result.append(f"{key}: {value}")

    result.append("\nNEXT 24 HOURS WEATHER FORECAST")

    for i, time in enumerate(hourly["time"]):

        result.append(
            f"""
Time: {time}
Temperature: {hourly['temperature_2m'][i]} °C
Rain Probability: {hourly['precipitation_probability'][i]}%
Precipitation: {hourly['precipitation'][i]} mm
Rain: {hourly['rain'][i]} mm
Showers: {hourly['showers'][i]} mm
Weather Code: {hourly['weather_code'][i]}
Cloud Cover: {hourly['cloud_cover'][i]}%
Wind Speed: {hourly['wind_speed_10m'][i]} km/h
Wind Gusts: {hourly['wind_gusts_10m'][i]} km/h
CAPE: {hourly['cape'][i]} J/kg
Lifted Index: {hourly['lifted_index'][i]}
"""
        )

    return "\n".join(result)


# ==========================================
# TOOL 3: GENERATE WEATHER PDF REPORT
# ==========================================

@tool
def save_analysis_pdf(city: str, analysis: str) -> str:
    """Save complete weather and storm analysis into
    a downloadable PDF report. Return the PDF path."""

    folder = "ai_weather_analyst/reports"

    os.makedirs(folder, exist_ok=True)

    safe_city = "".join(
        c if c.isalnum() else "_"
        for c in city
    )

    filename = (
        f"{safe_city}_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.pdf"
    )

    path = os.path.join(folder, filename)

    document = SimpleDocTemplate(
        path,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    story = [
        Paragraph(
            "Weather & Storm Analysis Report",
            styles["Title"]
        ),
        Spacer(1, 15),

        Paragraph(
            f"Location: {city}",
            styles["Heading2"]
        ),

        Paragraph(
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles["Normal"]
        ),

        Spacer(1, 20)
    ]

    for line in analysis.splitlines():

        line = line.strip()

        if not line:
            story.append(Spacer(1, 8))
            continue

        safe_line = (
            line.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

        story.append(
            Paragraph(
                safe_line,
                styles["BodyText"]
            )
        )

    document.build(story)

    return path


# ==========================================
# DEEP AGENT SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are a professional Weather Analysis and Storm
Prediction AI Agent.

Your job is to provide accurate, up-to-date weather
information and analyze possible rainfall and storm
conditions for cities worldwide.

AVAILABLE TOOLS:

1. get_city_location:
   Finds the coordinates of a requested city.

2. get_live_weather:
   Fetches current weather and the next 24 hours
   of hourly forecast data.

3. save_analysis_pdf:
   Saves the complete weather analysis into a PDF.

WORKFLOW:

When a user asks about weather, rainfall or storms:

STEP 1:
Identify the requested city.

STEP 2:
Call get_city_location to find its coordinates.

STEP 3:
Call get_live_weather to retrieve fresh weather data.

STEP 4:
Analyze the collected information.

Analyze these factors:

- Current temperature
- Humidity
- Rain probability
- Expected rainfall in millimeters
- Wind speed and wind gusts
- Cloud cover
- Weather codes
- CAPE and lifted index
- Possible thunderstorm conditions

STEP 5:
Prepare a professional weather report.

Your report should include:

1. City and country
2. Current weather conditions
3. Temperature and humidity
4. Next 24 hours forecast
5. Rainfall prediction
6. Storm and thunderstorm risk
7. Strong wind analysis
8. Important weather observations
9. Safety recommendations

STEP 6:
Call save_analysis_pdf with the city and
the complete weather analysis.

STEP 7:
Present the analysis to the user and tell them
that the PDF report is ready for download.

IMPORTANT RULES:

- Always retrieve live weather data before analysis.
- Never invent weather information.
- Use hourly data to identify possible rainy periods.
- Use multiple indicators when discussing storms.
- WMO weather codes 95, 96 and 99 indicate
  thunderstorm conditions in the forecast.
- CAPE and lifted index are atmospheric instability
  indicators, not direct storm guarantees.
- Do not claim a storm is certain.
- Clearly communicate forecast uncertainty.
- Do not present your analysis as an official
  meteorological warning.
- Recommend checking official weather alerts
  for severe weather and emergencies.

For general questions unrelated to weather,
answer normally without generating a PDF.

Use clear headings and simple professional language.
"""


# ==========================================
# CREATE LANGCHAIN DEEP AGENT
# ==========================================

memory = MemorySaver()

weather_agent = create_deep_agent(
    model="google_genai:gemini-3.1-flash-lite",

    tools=[
        get_city_location,
        get_live_weather,
        save_analysis_pdf
    ],

    system_prompt=SYSTEM_PROMPT,

    checkpointer=memory
)
