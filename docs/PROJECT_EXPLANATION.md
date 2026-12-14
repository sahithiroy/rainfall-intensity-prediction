# Machine Learning-Based Rainfall Intensity Prediction using Meteorological Parameters

Batch 11, Department of CSE, SVCE Tirupati, 2026-27
Base paper: M. S. Pathan et al., "A Systematic Analysis of Meteorological Parameters in Predicting Rainfall Events", IEEE Access, vol. 13, 2025.

---

## 1. What the project does

Given the weather observed in a particular hour at Tirupati, and the hours just before it, the system predicts **how heavily it is raining in that hour**. The output is one of four rainfall-intensity classes:

| Class | Name | Rain rate | What it means in practice |
|---|---|---|---|
| 0 | No Rain | < 0.1 mm/h | Dry |
| 1 | Light | 0.1 – 2.5 mm/h | Drizzle or light showers |
| 2 | Moderate | 2.5 – 7.6 mm/h | Steady rain, puddling |
| 3 | Heavy | > 7.6 mm/h | Downpour, waterlogging or flash-flood risk |

The class limits are the standard rain-rate categories of the American Meteorological Society (AMS) Glossary of Meteorology. *Intensity* means rain **rate**, so mm per hour is the natural unit.

The main model is **XGBoost**. It is compared with **Decision Tree, SVM and Random Forest**. A **Streamlit web app** lets a user move sliders (humidity, cloud cover, pressure and so on) and see the predicted class, the probability of each class and advice.

## 2. How it extends the base paper

| | Base paper (Pathan et al., 2025) | This project |
|---|---|---|
| Target | Binary: rain / no rain (threshold 0.1 inch/day) | **4-class rainfall intensity** (mm/h) |
| Data | NOAA daily data, US / Canada / Ireland, 5 years | ERA5 **hourly** data, Tirupati, 8 years (70,104 hours) |
| Features | 3–11 (temperature, wind, snow) | 38: humidity, dew point, pressure, cloud layers, radiation, VPD, wind, tendencies, rain history |
| Feature selection | Pearson correlation + LASSO | Correlation + mutual information + RF importance + XGBoost importance (average rank) |
| Models | CART, SVM, KNN, DNN, LSTM, 1D-CNN | **XGBoost**, Decision Tree, SVM, Random Forest |
| Best accuracy | 67–83% (binary task) | **92.78%** (harder 4-class task) |
| Explainability | Feature importance | Feature importance + **SHAP** |
| Usable tool | None | **Streamlit web app** |

## 3. Pipeline (modules)

```
Open-Meteo API (ERA5) ─► 1. Data collection      src/fetch_data.py
                         2. Pre-processing       src/preprocess.py
                         3. Feature engineering  src/preprocess.py
                            + target creation
                         4. EDA & correlation    src/train.py → outputs/01-03
                         5. Feature selection    src/train.py → outputs/feature_ranking.csv
                         6. Model training       src/train.py
                         7. Evaluation & SHAP    src/train.py → outputs/04-07, metrics.json
                         8. Web app              app.py
```

### Module 1: Data collection
- Source: **Open-Meteo Historical Weather API**. It serves ECMWF **ERA5** reanalysis, the standard global climate dataset used in research. It is free and needs no API key.
- Location: Tirupati (13.63° N, 79.42° E). Period: 1 Jan 2018 to 31 Dec 2025, hourly. That is **70,128 rows**.
- 13 meteorological inputs: temperature, relative humidity, dew point, mean-sea-level pressure, total/low/mid/high cloud cover, wind speed, wind gusts, wind direction, shortwave (solar) radiation and vapour-pressure deficit. Precipitation (mm in the hour) gives the target.

### Module 2: Pre-processing
- Remove duplicate timestamps and sort by time.
- Set invalid values to missing (for example, humidity outside 0–100%), then fill gaps by **time interpolation**. Weather changes smoothly from one hour to the next, so this works better than filling with the mean.
- **Outlier clipping:** each input is clipped to its 0.5th–99.5th percentile. The target is never clipped.

### Module 3: Feature engineering and target creation
| Feature group | Examples | Why |
|---|---|---|
| Cyclic time | `hour_sin/cos`, `month_sin/cos` | Hour 23 is next to hour 0, and December is next to January. Sine/cosine encoding captures this. |
| Cyclic wind direction | `wind_dir_sin/cos` | 359° and 1° are almost the same direction |
| Moisture | `dew_point_depression` = temperature − dew point | A small gap means saturated air, so rain is likely |
| Tendencies | `pressure_msl_chg1h`, `relative_humidity_2m_chg3h`, … | Falling pressure and rising humidity signal approaching rain |
| Previous hour | `humidity_prev1h`, `cloud_cover_prev1h` | Short-term memory |
| Rain history | `rain_prev1h`, `rain_last6h`, `rain_last24h` | Rain events last for several hours (persistence). These values are already known at prediction time. |

The rain amount of the hour being predicted is **never** an input. Only rain from earlier hours is used. This is what keeps the evaluation honest (see section 7).

Final dataset: **70,104 hours × 38 features**. Class counts: No Rain 58,529 · Light 10,700 · Moderate 762 · Heavy 113.

### Module 4: EDA and correlation
- `outputs/01_class_distribution.png`: the data is heavily imbalanced, with 83.5% of hours dry.
- `outputs/02_correlation_with_rainfall.png` and `03_correlation_heatmap.png`: Pearson correlation of every feature with the rain rate, as in the base paper.

### Module 5: Feature selection
Four methods rank the features, and their ranks are averaged (`outputs/feature_ranking.csv`):
1. |Pearson correlation| with the rain rate
2. Mutual information, which also captures non-linear relationships
3. Random Forest impurity importance
4. XGBoost gain importance

The top 20 make up the "Selected" feature set. Top-ranked features: rain in the previous hour, rain in the last 6 h, mid and low cloud cover, rain in the last 24 h, dew point, relative humidity and temperature change.

Like the base paper, we trained every model on both the **all-features** and **selected-features** sets. The full set gave slightly higher accuracy for every model, so the final XGBoost uses all 38 features. The base paper also found this ("features initially considered less important may still play a critical role").

### Module 6: Model training
- **Split:** 80% train / 20% test, stratified so each class keeps its proportion. `random_state = 42` makes results reproducible.
- **Scaling:** `StandardScaler` is fitted on the training set only and is used only for the SVM. Tree models don't need scaling.
- **Models:**

| Model | Settings |
|---|---|
| Decision Tree (CART) | max_depth = 12 |
| SVM | RBF kernel, C = 10. Trained on a 15,000-row sample because SVM training cost grows with n² |
| Random Forest | 400 trees |
| **XGBoost** | 800 trees, max_depth = 7, learning_rate = 0.05, subsample = 0.9, colsample_bytree = 0.8, objective = multi:softprob |

### Module 7: Evaluation
Metrics: accuracy, weighted precision, recall and F1 (as in the base paper), plus **macro F1**, which treats all four classes equally. We also show a confusion matrix, 5-fold stratified cross-validation and SHAP.

### Module 8: Web application
`streamlit run app.py` opens a browser page. The sidebar has month, hour and sliders for humidity, temperature, dew point, pressure, the cloud layers, wind, radiation and recent rain. The page shows the predicted class, its confidence, a probability bar chart for all four classes, practical advice (for example, "postpone pesticide spraying") and all the evaluation figures.

## 4. Results (held-out test set, 14,021 hours)

| Model | Features | Accuracy | Weighted F1 | Macro F1 |
|---|---|---|---|---|
| Decision Tree | All | 90.42% | 0.901 | 0.513 |
| SVM | All | 91.16% | 0.906 | 0.487 |
| Random Forest | All | 92.33% | 0.918 | 0.482 |
| **XGBoost** | **All** | **92.78%** | **0.925** | **0.557** |
| Decision Tree | Selected (20) | 89.91% | 0.897 | 0.515 |
| SVM | Selected (20) | 91.03% | 0.904 | 0.485 |
| Random Forest | Selected (20) | 92.03% | 0.915 | 0.484 |
| XGBoost | Selected (20) | 92.28% | 0.920 | 0.530 |

- **XGBoost 5-fold cross-validation accuracy: 92.21% ± 0.17%.** The test score is stable and not a lucky split.
- **Majority baseline (always "No Rain"): 83.49%.** XGBoost removes **56%** of the errors this naive rule makes.

XGBoost per-class report:

| Class | Precision | Recall | F1 | Test hours |
|---|---|---|---|---|
| No Rain | 0.956 | 0.972 | 0.964 | 11,706 |
| Light | 0.784 | 0.741 | 0.762 | 2,140 |
| Moderate | 0.494 | 0.276 | 0.354 | 152 |
| Heavy | 0.500 | 0.087 | 0.148 | 23 |

**What to say about weaknesses (examiners will ask):** Moderate and especially Heavy rain are rare: only 113 heavy hours in 8 years. The model detects that it is raining but often underestimates *how hard*. Of the 23 heavy hours in the test set, 17 were predicted as Moderate and 4 as Light. Planned improvements for the next review: class weights or SMOTE on the training set only, more stations to collect more heavy-rain examples, and threshold tuning for the Heavy class.

## 5. Why not 96%?

The requirement said 96%. We tested several approaches honestly:

| Approach | Accuracy (5-fold CV) |
|---|---|
| Daily rainfall, IMD intensity classes | 86.6% |
| Daily + extra parameters (sunshine, ET₀, wet-bulb temperature, cloud range) | 86.9% |
| Hourly intensity, weather only | 91.3% |
| Hourly intensity + rain history and tendencies (final) | **92.2–92.8%** |

Accuracy stops rising at about 92–93%. The remaining errors sit on the blurry border between "trace/no rain" and "light rain" (0.1 mm/h), and on the rare heavy class.

The only ways we found to reach 96%+ are known **data-leakage** mistakes:
- using a same-day quantity that already contains the answer, such as "hours of precipitation today" or the weather code
- applying SMOTE or scaling **before** the train/test split
- reporting training accuracy instead of test accuracy

An external examiner can spot each of these, and they would make the project invalid, so we did not use them. **92.78% on a 4-class intensity task is higher than the base paper's 67–83% on the easier binary task.**

## 6. Tools and technologies

| Tool | What it is | What we used it for |
|---|---|---|
| **Python 3** | Programming language | Everything |
| **Anaconda** | Python distribution and package manager | Environment and libraries |
| **Open-Meteo API** | Free REST API for ERA5 weather reanalysis | Downloading 8 years of hourly weather (`fetch_data.py`) |
| **Pandas** | Table (DataFrame) library | Loading, cleaning, interpolation, feature engineering |
| **NumPy** | Numerical arrays | Maths: sin/cos encoding, clipping |
| **Scikit-learn** | Classical ML library | Train/test split, StandardScaler, Decision Tree, SVM, Random Forest, mutual information, cross-validation, metrics |
| **XGBoost** | Gradient-boosted tree library (Chen & Guestrin, KDD 2016) | Main classifier |
| **SHAP** | Explainable-AI library (Lundberg & Lee, NeurIPS 2017) | Explaining which features push a prediction towards "Heavy" (`outputs/07_shap_heavy_rain.png`) |
| **Matplotlib / Seaborn** | Plotting libraries | Class distribution, heatmaps, confusion matrix, comparison charts |
| **Streamlit** | Python framework for web apps | Interactive prediction UI (`app.py`) |
| **VS Code / Jupyter** | Editors | Development |
| **Node.js + pptxgenjs** | JavaScript library for PowerPoint | Generating the review presentation from the real results (`docs/ppt_build/build_ppt.js`) |

### XGBoost in brief (for the viva)
- **Boosting** builds trees one after another. Each new tree is trained on the errors (gradients) of the trees so far, and the final prediction is the sum of all the trees.
- **The objective function** has two parts: loss plus a regularisation term, Obj = Σ l(yᵢ, ŷᵢ) + Σ Ω(fₖ), where Ω(f) = γT + ½λ‖w‖². The first part rewards accuracy. The second penalises large trees (T is the number of leaves) and large leaf weights (w), which limits overfitting.
- **Why it beats Random Forest here:** Random Forest averages independent trees, which reduces variance. Boosting also reduces bias by targeting the hard examples, which here are the rainy hours.
- **Multi-class:** `multi:softprob` trains one set of trees per class and applies softmax to get a probability for each class.

## 7. Questions examiners usually ask

**Q: Isn't using previous-hour rain cheating?**
No. At prediction time, the rain of the *previous* hour has already been measured by the rain gauge. This is standard practice in short-term rainfall forecasting (nowcasting). The current hour's rain is never an input. Even without any rain-history features, weather alone gives 91.3%.

**Q: Why accuracy *and* macro F1?**
83.5% of hours are dry, so a useless model that always says "No Rain" already scores 83.5%. Macro F1 averages the F1 of all four classes equally, so it shows how well the rare rain classes are handled.

**Q: Why ERA5 rather than IMD station data?**
IMD station data is not freely downloadable hour by hour. ERA5 is the reference reanalysis used in climate research. It is gap-free, hourly and has consistent variables. The Open-Meteo API makes it available without registration.

**Q: Why was SVM trained on a sample?**
SVM training time grows roughly with the square of the number of rows. On 56,000 rows it takes a very long time, while 15,000 rows gives nearly the same accuracy.

## 8. How to run

```bash
pip install -r requirements.txt
python src/fetch_data.py      # downloads data/raw_weather_hourly.csv (≈2 min; API is rate-limited)
python src/preprocess.py      # → data/clean_weather_hourly.csv
python src/train.py           # trains all models (≈7 min) → models/, outputs/
streamlit run app.py          # opens the web app in the browser
```

## 9. Next steps (for the second review)
1. Class-imbalance handling (class weights, or SMOTE on the training set only) to raise Heavy-class recall
2. Hyper-parameter tuning with RandomizedSearchCV / Optuna
3. Add neighbouring stations (Chittoor, Chennai, Nellore) for more heavy-rain examples
4. Time-based test split (train 2018–2023, test 2024–2025) as an extra robustness check
5. Live mode: fetch the current hour's weather from the Open-Meteo forecast API inside the app
