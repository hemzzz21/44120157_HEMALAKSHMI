https://github.com/hemzzz21/44120157_HEMALAKSHMI/blob/main/Weather%20Report%20%26%20Farm%20Advisory%20and%202%20more%20pages%20-%20Personal%20-%20Microsoft%E2%80%8B%20Edge%202026-12-07%2015-39-30.mp4# 4-mini-project

# 🌦️ Weather Report & Farm Advisory

## 📌 Project Overview

Weather Report & Farm Advisory is an AI-powered productivity application designed to help farmers make better agricultural decisions using historical weather data.

The application analyzes daily weather information such as temperature, rainfall, humidity, and wind speed. It identifies unusual weather conditions and generates useful farming recommendations for irrigation, spraying, and outdoor field activities.

By combining Python, Streamlit, Pandas, and Groq AI, the system transforms raw weather data into understandable summaries and actionable farm advisories.

**Category:** Productivity  
**Domain:** Agriculture  
**Project Type:** Generative AI Mini Project

## 🎯 Objectives

- Analyze historical weather information.
- Help farmers plan agricultural activities efficiently.
- Identify heavy rainfall and extreme heat conditions.
- Generate AI-based farming recommendations.
- Reduce manual weather data analysis.
- Provide weather summaries in regional languages.
- Improve agricultural planning and productivity.

## ✨ Key Features

### 1. Weather Data Upload
- Upload weather information through CSV files.
- Validate the uploaded dataset.
- Display structured weather records.
- Identify missing or invalid readings.

### 2. Location and Date Filtering
- Select locations such as Chennai, Coimbatore, and Madurai.
- Choose a specific date range.
- Analyze weather conditions for selected locations.

### 3. Weather Hazard Detection

The application automatically identifies important weather conditions using predefined thresholds.

| Condition | Detection Threshold |
|---|---|
| Heavy Rainfall | Greater than 64.5 mm |
| Extreme Heat | Greater than 40°C |
| Missing Readings | Missing weather values |

### 4. AI-Powered Farm Advisory

Uses Groq AI to generate recommendations for:

- Irrigation scheduling.
- Spraying activities.
- Outdoor agricultural work.
- Heavy rainfall precautions.
- Extreme heat precautions.

### 5. Weather Visualization

- Daily maximum temperature charts.
- Daily rainfall charts.
- Weather hazard indicators.
- Interactive weather data tables.

### 6. Multilingual Support

Generates translated weather summaries and farm advisories in:

- English
- Tamil
- Hindi
- Telugu
- Kannada
- Malayalam

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive web application |
| Pandas | Weather data processing and calculations |
| Groq API | AI-powered text generation |
| GPT-OSS-120B | AI language model |
| Altair | Weather data visualization |
| JSON | Structured AI advisory output |
| CSV | Weather dataset storage |
| Python-dotenv | Environment variable management |

## 📊 Dataset Information

The project uses a weather dataset named `weather_daily.csv`.

The complete project dataset contains 195 daily weather records covering three locations:

- Chennai
- Coimbatore
- Madurai

### Dataset Columns

| Column Name | Description |
|---|---|
| date | Weather observation date |
| location | City or location name |
| temp_max_c | Maximum temperature in Celsius |
| temp_min_c | Minimum temperature in Celsius |
| rain_mm | Daily rainfall in millimetres |
| humidity_pct | Humidity percentage |
| wind_kmph | Wind speed in kilometres per hour |

### Sample Dataset

| Date | Location | Max Temp | Min Temp | Rainfall |
|---|---|---:|---:|---:|
| 2026-03-01 | Chennai | 35.9°C | 29.8°C | 0.0 mm |
| 2026-03-02 | Chennai | 36.0°C | 26.4°C | 0.0 mm |
| 2026-03-03 | Chennai | 34.0°C | 26.0°C | 0.0 mm |
| 2026-03-11 | Chennai | 34.7°C | 27.9°C | 300.0 mm |
| 2026-03-14 | Chennai | 34.2°C | 27.4°C | 79.5 mm |

The dataset also contains missing readings to test the application's data validation and missing-value detection capabilities.

## ⚙️ How the System Works

1. **Upload Dataset:** The user uploads a weather CSV file.
2. **Data Validation:** Python and Pandas validate the required columns and weather readings.
3. **Location Filtering:** The user selects a city and date range.
4. **Weather Analysis:** Pandas calculates averages, rainfall totals, and weather statistics.
5. **Hazard Detection:** The system identifies heavy rainfall, extreme heat, and missing readings.
6. **AI Generation:** Groq AI generates weather summaries and day-wise farm recommendations.
7. **Date Validation:** Python checks that generated advisory dates belong to the selected dataset.
8. **Language Translation:** The user can translate the results into regional languages.
9. **Display Results:** The application displays charts, summaries, and farming recommendations.

## 🧠 AI Safety and Validation

The application follows important AI grounding rules:

- Uses uploaded historical weather data only.
- Does not generate future weather predictions.
- Performs mathematical calculations using Pandas.
- Sends filtered weather records to the AI model.
- Detects missing readings without guessing values.
- Validates advisory dates using Python.
- Avoids specific pesticide and chemical brand recommendations.
- Stores API keys securely using environment variables or Streamlit Secrets.

**Note:** This application provides historical weather analysis and farming guidance. It is not an official weather forecasting system.

## 📁 Project Structure

```text
Weather-
