# Rainfall Intensity Prediction using XGBoost

Predicts the hourly rainfall-intensity class (No Rain / Light / Moderate / Heavy) for Tirupati from meteorological parameters.
XGBoost **92.78% test accuracy** (5-fold CV 92.21%), compared with Decision Tree, SVM and Random Forest.

Full explanation, results and tools: [docs/PROJECT_EXPLANATION.md](docs/PROJECT_EXPLANATION.md)
First-review slides: [docs/First_Review_Rainfall_Intensity_Prediction.pptx](docs/First_Review_Rainfall_Intensity_Prediction.pptx)

## Setup

**Prerequisites:** Python 3.10 or newer, and Git.

### 1. Clone the repository
```bash
git clone https://github.com/sahithiroy/rainfall-intensity-prediction.git
cd rainfall-intensity-prediction
```

### 2. Create a virtual environment
```bash
python -m venv venv
```

### 3. Activate it

| OS / shell | Command |
|---|---|
| Windows (PowerShell) | `venv\Scripts\Activate.ps1` |
| Windows (cmd) | `venv\Scripts\activate.bat` |
| Windows (Git Bash) | `source venv/Scripts/activate` |
| macOS / Linux | `source venv/bin/activate` |

You should see `(venv)` at the start of your prompt.

> If PowerShell blocks activation with "running scripts is disabled", run this once and retry:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 4. Install the requirements
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run

The repo already includes the cleaned data (`data/`) and the trained model (`models/`), so you can start the web app straight away:
```bash
streamlit run app.py
```
It opens at http://localhost:8501.

### Rebuild everything from scratch (optional)
```bash
python src/fetch_data.py     # download hourly ERA5 data (Open-Meteo, no key)
python src/preprocess.py     # clean + features + intensity classes
python src/train.py          # train/evaluate all models, save figures and model
streamlit run app.py         # web app
```

### Run the tests
```bash
python -m pytest -v tests
```

When you are done, leave the virtual environment with `deactivate`.

## Live mode (current weather, free)

At the top of the sidebar, choose **Input mode → Live (Open-Meteo)**. The app downloads the current weather for Tirupati from the free [Open-Meteo forecast API](https://open-meteo.com/en/docs) and predicts the rainfall intensity for this hour, with no sliders to set. It's free and needs no API key or sign-up, only an internet connection.

What you see:
- **This hour:** the predicted class, its confidence and the advice, as in manual mode.
- **Next hours:** a table for the next 6 hours with the predicted class, confidence and chance of rain. The chance of rain is 100% minus the No Rain probability. These hours use Open-Meteo's *forecast* weather as input, so they are less certain than the current hour.
- **Live weather used for this hour:** the values the model received. It also shows Open-Meteo's own rain estimate for comparison.

How it works: the app fetches the same 13 hourly variables the model was trained on, for the last 2 days and the next 2 days, in Indian time (IST). It then builds the 38 features with the **same code used in training** (`add_features` in `src/preprocess.py`), so tendencies and rain history come from real past hours, not from sliders. Data is cached for 15 minutes. Use **Refresh live data** to fetch again.

You can change the latitude and longitude, but the model was trained on Tirupati only, so other places may be less reliable; the app shows a warning. With no internet, the app shows an error and manual mode keeps working.

## Test examples for the app

These are for **Manual (sliders)** mode, the default. Set the sidebar sliders to one of these columns and check the prediction. Each one was checked against the app.

| Slider | ☀️ No Rain (summer) | ☀️ No Rain (winter) | 🌦️ Light | 🌧️ Moderate | ⛈️ Heavy (July) | ⛈️ Heavy (October) |
|---|---|---|---|---|---|---|
| Month | May | January | August | December | July | October |
| Hour of day | 14 | 9 | 18 | 2 | 2 | 1 |
| Relative humidity (%) | 30 | 60 | 85 | 94 | 93 | 96 |
| Temperature (°C) | 38 | 24 | 26 | 22 | 25.2 | 23.6 |
| Dew point (°C) | 18 | 16 | 23 | 21 | 23.9 | 23 |
| Sea-level pressure (hPa) | 1006 | 1014 | 1005 | 1001 | 1004 | 1007.6 |
| Total cloud cover (%) | 10 | 15 | 95 | 100 | 100 | 100 |
| Low cloud cover (%) | 0 | 5 | 40 | 100 | 43 | 100 |
| Mid cloud cover (%) | 0 | 0 | 60 | 100 | 100 | 100 |
| High cloud cover (%) | 10 | 10 | 80 | 100 | 97 | 100 |
| Wind speed (km/h) | 12 | 6 | 12 | 21 | 4 | 3.3 |
| Wind gusts (km/h) | 25 | 14 | 30 | 51 | 29 | 15 |
| Solar radiation (W/m²) | 850 | 400 | 50 | 0 | 0 | 0 |
| Rain in the previous hour (mm) | 0 | 0 | 0.3 | 9 | 3.1 | 3.3 |
| Rain in the last 6 hours (mm) | 0 | 0 | 1 | 30 | 4.1 | 17.7 |
| Rain in the last 24 hours (mm) | 0 | 0 | 5 | 58 | 9.1 | 40 |
| **Expected result** | **No Rain, 100%** | **No Rain, 100%** | **Light, 97%** | **Moderate, 99%** | **Heavy, 65%** | **Heavy, 53%** |

### Recent changes: pressure drop and humidity rise

The sidebar has a **Recent changes (optional)** section with sliders for how pressure, humidity and temperature changed over the last 1 and 3 hours. They all start at 0 ("no change"). Heavy rain usually arrives with **humidity rising, temperature falling and pressure dipping**, so these sliders make a Heavy prediction much more confident.

Keep a Heavy column above, open **Recent changes (optional)** and set:

| Recent-change slider | Value | Meaning |
|---|---|---|
| Pressure change, last 1 h (hPa) | -0.5 | pressure dropping |
| Pressure change, last 3 h (hPa) | -1.5 | pressure dropping |
| Humidity change, last 1 h (%) | +5 | humidity rising |
| Humidity change, last 3 h (%) | +8 | humidity rising |
| Temperature change, last 1 h (°C) | -1 | rain cooling the air |
| Temperature change, last 3 h (°C) | -2 | rain cooling the air |

| Example | All changes at 0 | With the changes above |
|---|---|---|
| ⛈️ Heavy (July) | Heavy, 65% | **Heavy, 88%** |
| ⛈️ Heavy (October) | Heavy, 53% | **Heavy, 73%** |

**Try it yourself** (Heavy (July) column, watch the probability chart):

| Step | What you change | Result |
|---|---|---|
| 1 | All changes at 0 | Heavy, 65% |
| 2 | Humidity +5 (1 h) and +8 (3 h) only | Light, 45% |
| 3 | Also temperature -1 (1 h) and -2 (3 h) | Heavy, 90% |
| 4 | Also pressure -0.5 (1 h) and -1.5 (3 h) | Heavy, 88% |

The model looks at the changes together, not one at a time. Humidity rising while the air stays warm doesn't look like heavy rain to it, but humidity rising while the air cools does.

## Layout
```
data/      raw + cleaned hourly data
src/       fetch_data.py, preprocess.py, train.py, live.py (Open-Meteo live mode)
models/    xgb_model.json, meta.json
outputs/   figures (01-07), metrics.json, model_comparison.csv, feature_ranking.csv
docs/      PROJECT_EXPLANATION.md, first-review PPT (+ ppt_build/ generator)
app.py     Streamlit app
```
