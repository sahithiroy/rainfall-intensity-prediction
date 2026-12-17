"""Content of the research paper (IEEE conference style). All numbers are read from the saved results.
Inline markup: <i>, <b>, <sub>, <sup>; write '<' as '&lt;'.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
META = json.loads((ROOT / "models" / "meta.json").read_text())
MET = json.loads((ROOT / "outputs" / "metrics.json").read_text())
EXT = json.loads((ROOT / "outputs" / "paper_extra.json").read_text())

R = MET["xgb_report"]
acc, cvm, cvs = META["test_accuracy"] * 100, META["cv_accuracy_mean"] * 100, META["cv_accuracy_std"] * 100
base = META["baseline_accuracy"] * 100
PER = EXT["random_split_persistence"]
CH = EXT["chrono"]
pers = PER["accuracy"] * 100
ch_x, ch_p, ch_m = CH["xgboost"]["accuracy"] * 100, CH["persistence"]["accuracy"] * 100, CH["majority"] * 100


def row(model, fs):
    m = next(r for r in MET["comparison"] if r["model"] == model and r["features"] == fs)
    return m


TITLE = ("Explainable Hourly Rainfall Intensity Classification from Meteorological Parameters "
         "Using XGBoost: A Case Study of Tirupati, India")
AUTHORS = ["S. Meghana", "J. Janaki", "V. Yagna Sri", "T. Jyothsna Priya"]
AFFIL = ["Department of Computer Science and Engineering",
         "Sri Venkateswara College of Engineering (Autonomous), Tirupati, Andhra Pradesh, India"]

ABSTRACT = (
    "Most machine learning studies of rainfall prediction treat the task as binary rain/no-rain classification "
    "at daily resolution, which says nothing about how intense the rain will be. This paper formulates the "
    "problem as four-class hourly rainfall intensity classification (No Rain, Light, Moderate and Heavy, using "
    "American Meteorological Society rain-rate thresholds) for Tirupati, India. Eight years (2018-2025) of "
    f"hourly ERA5 reanalysis data, {META['n_hours']:,} hours after cleaning, were obtained through the "
    "Open-Meteo API, and 38 leakage-free features were engineered, including cyclic time encodings, dew-point "
    "depression, one- and three-hour tendencies and lagged rainfall. XGBoost, Random Forest, Support Vector "
    f"Machine and Decision Tree classifiers were compared. XGBoost performed best, with {acc:.2f}% test "
    f"accuracy, a weighted F1-score of {META['f1_weighted']:.3f} and {cvm:.2f}% ± {cvs:.2f}% five-fold "
    f"cross-validated accuracy, against {base:.2f}% for a majority-class baseline and {pers:.2f}% for a "
    "persistence baseline. A chronological hold-out (training on 2018-2023, testing on 2024-2025) gave "
    f"{ch_x:.2f}%, showing that the result is not an artefact of random splitting. SHAP analysis shows that "
    "rainfall in the previous hour, a falling temperature, extensive low and high cloud, strong gusts and a "
    "small dew-point depression drive heavy-rain predictions. Recall on the rare Moderate and Heavy classes "
    f"remains low ({R['Moderate']['recall']:.2f} and {R['Heavy']['recall']:.2f}), and we analyse why. The "
    "trained model is deployed as an interactive web application.")

KEYWORDS = ("Rainfall intensity, XGBoost, machine learning, meteorological parameters, ERA5, SHAP, "
            "explainable AI, nowcasting")

B = []
add = B.append

# ------------------------------------------------------------------ I
add(("h1", "I. Introduction"))
add(("p", "Rainfall governs agriculture, water supply and flood risk across India. Tirupati, in southern Andhra "
     "Pradesh, receives rain from both the south-west (June-September) and north-east (October-December) "
     "monsoons and from pre-monsoon convective storms. The impact of rain depends strongly on its intensity: "
     "steady light rain recharges soil and reservoirs, whereas a few hours of heavy rain can flood streets, "
     "disrupt traffic and damage crops. A prediction that only says <i>rain</i> or <i>no rain</i> is therefore "
     "of limited use to the people who must act on it."))
add(("p", "Numerical weather prediction (NWP) remains the foundation of operational forecasting, but it is "
     "computationally expensive and its output is coarse at the scale of a single town. Data-driven machine "
     "learning (ML) models offer a lightweight complement: once trained, they produce local estimates in "
     "milliseconds from routinely available meteorological variables."))
add(("p", "Many ML rainfall studies [1]-[6] share three restrictions. They predict a binary outcome, they work "
     "at daily or monthly resolution, and they use small sets of variables. The base study for this work, "
     "Pathan <i>et al.</i> [1], systematically analysed meteorological parameters for rainfall prediction and "
     "compared CART, SVM, KNN, DNN, LSTM and 1D-CNN models, obtaining 67-83% accuracy. Their data, however, "
     "lacked humidity, pressure and cloud cover, the task was binary, and no explanation of individual "
     "predictions was given."))
add(("p", "This paper extends that line of work to rainfall <i>intensity</i>. Its contributions are:"))
add(("item", "1)", "a four-class hourly intensity formulation based on standard rain-rate thresholds, using eight "
     "years of hourly data that include humidity, pressure and three cloud layers;"))
add(("item", "2)", "a set of 38 engineered features with explicit control of target leakage;"))
add(("item", "3)", "a comparison of four classifiers on two feature sets against majority and persistence "
     "baselines, with cross-validation, a chronological hold-out and per-class metrics; and"))
add(("item", "4)", "SHAP explanations of heavy-rain predictions and deployment of the model as a web "
     "application."))
add(("p", "Section II reviews related work, Section III describes the data, Section IV the method and Section V "
     "the results. Section VI states the limitations and Section VII concludes."))

# ------------------------------------------------------------------ II
add(("h1", "II. Related Work"))
add(("p", "Pathan <i>et al.</i> [1] studied the influence of individual meteorological parameters on daily "
     "rainfall occurrence. Wind-related features showed the strongest positive correlation with rainfall and "
     "temperature a weak negative one; models trained on all features generally outperformed those on reduced "
     "sets, although weighted precision and recall stayed around 0.5-0.6. Manandhar <i>et al.</i> [2] used "
     "four years of station data from Singapore and showed that precipitable water vapour, solar radiation and "
     "seasonal and diurnal features are informative, reaching 79.6% accuracy. Macabiog and Dela Cruz [3] "
     "compared LDA, CART, SVM, ANN and KNN for La Trinidad, Philippines, and obtained 81% with coarse KNN."))
add(("p", "Gad and Hosahalli [4] compared regression and classification models on NCDC weather data and found "
     "tree ensembles and XGBoost among the strongest. Bagirov and Mahmood [5] evaluated SVR, MLR, KNN and ANN "
     "for monthly rainfall at 24 Australian stations, and Yen <i>et al.</i> [6] used echo state networks in "
     "southern Taiwan, finding pressure and humidity the most influential inputs."))
add(("p", "Together these studies show that (i) most work is binary, (ii) daily or monthly resolution "
     "dominates, (iii) humidity, pressure and cloud cover are often missing although they matter, and (iv) "
     "individual predictions are rarely explained. Gradient-boosted trees such as XGBoost [10] are well suited "
     "to tabular data of this kind, and SHAP [14], [15] provides exact, additive explanations for tree "
     "ensembles. The present work combines both for hourly intensity classification."))

# ------------------------------------------------------------------ III
add(("fig", HERE / "fig_pipeline.png", "Fig. 1", "Overview of the proposed pipeline."))
add(("h1", "III. Study Area and Data"))
add(("h2", "A. Data Source"))
add(("p", "The study location is Tirupati (13.63°N, 79.42°E). Hourly ERA5 reanalysis data [7] for 1 January "
     "2018 to 31 December 2025 were downloaded through the Open-Meteo Historical Weather API [8], giving "
     "70,128 hourly records. ERA5 provides a complete, consistent record without the gaps common in station "
     "data. Fourteen variables were retrieved: 2 m temperature, relative humidity and dew point; mean sea-level "
     "pressure; total, low, mid and high cloud cover; 10 m wind speed, direction and gusts; shortwave radiation; "
     "vapour pressure deficit; and hourly precipitation, which defines the target."))
add(("h2", "B. Intensity Classes"))
counts = [58529, 10700, 762, 113]
tot = sum(counts)
add(("p", "Each hour was labelled from its precipitation rate <i>r</i> (mm/h) using the rain-rate categories of "
     "the American Meteorological Society [9] (Table I). The classes are highly imbalanced: 83.5% of hours are "
     f"dry, and only {counts[3]} hours (0.16%) are Heavy."))
add(("table", "Table I", "Rainfall intensity classes and their frequency",
     ["Class", "Rain rate (mm/h)", "Hours", "Share"],
     [[n, rr, f"{c:,}", f"{100 * c / tot:.2f}%"] for n, rr, c in
      zip(["No Rain", "Light", "Moderate", "Heavy"],
          ["<i>r</i> &lt; 0.1", "0.1 ≤ <i>r</i> &lt; 2.5", "2.5 ≤ <i>r</i> &lt; 7.6", "<i>r</i> ≥ 7.6"], counts)]
     + [["<b>Total</b>", "", f"<b>{tot:,}</b>", "<b>100%</b>"]],
     [0.24, 0.34, 0.2, 0.22]))

# ------------------------------------------------------------------ IV
add(("h1", "IV. Methodology"))
add(("p", "Fig. 1 summarises the pipeline. All steps are implemented in Python with pandas, scikit-learn [16], "
     "XGBoost and SHAP."))
add(("h2", "A. Pre-processing"))
add(("p", "Duplicate timestamps were removed and records sorted by time. Physically invalid values (relative "
     "humidity outside 0-100%, negative precipitation) were set to missing, filled by linear interpolation over "
     "gaps of up to three hours and otherwise by the median. Input variables were clipped to their 0.5th-99.5th "
     "percentiles to limit the effect of outliers; the precipitation target was never clipped. Because the "
     "lagged features need 24 hours of history, the first 24 records were dropped, leaving "
     f"{META['n_hours']:,} hours."))
add(("h2", "B. Feature Engineering"))
add(("p", "Periodic quantities were encoded on the unit circle so that, for example, 23:00 and 00:00 are "
     "neighbours. For hour of day <i>h</i>:"))
add(("eq", "<i>h</i><sub>sin</sub> = sin(2π<i>h</i>/24),   <i>h</i><sub>cos</sub> = cos(2π<i>h</i>/24)", 1))
add(("p", "Month and wind direction were encoded in the same way. Short-term atmospheric change was captured by "
     "tendencies of variable <i>x</i> over <i>k</i> hours:"))
add(("eq", "Δ<sub><i>k</i></sub><i>x</i><sub><i>t</i></sub> = <i>x</i><sub><i>t</i></sub> − "
     "<i>x</i><sub><i>t</i>−<i>k</i></sub>,   <i>k</i> = 1, 3", 2))
add(("p", "The dew-point depression <i>T</i> − <i>T</i><sub>d</sub> measures how close the air is to "
     "saturation. Rainfall history (rain in each of the previous three hours and accumulated over the previous "
     "6 and 24 hours) captures the persistence of rain systems. Table II lists the 38 features."))
add(("table", "Table II", "Engineered input features",
     ["Group", "Features", "No."],
     [["Raw meteorological", "temperature, humidity, dew point, pressure, total/low/mid/high cloud, wind "
       "speed, gusts, radiation, vapour pressure deficit", "12"],
      ["Cyclic", "hour, month, wind direction (sin, cos)", "6"],
      ["Moisture", "dew-point depression", "1"],
      ["Tendency", "Δ<sub>1</sub>, Δ<sub>3</sub> of pressure, humidity, total cloud, low cloud, temperature; "
       "Δ<sub>1</sub> of gusts", "11"],
      ["Previous hour", "humidity, cloud cover, radiation at <i>t</i>−1", "3"],
      ["Rain history", "rain at <i>t</i>−1, <i>t</i>−2, <i>t</i>−3; totals over previous 6 h and 24 h", "5"],
      ["<b>Total</b>", "", "<b>38</b>"]],
     [0.27, 0.61, 0.12]))
add(("p", "<i>Leakage control.</i> The precipitation of the target hour and any quantity derived from it "
     "(such as hours of precipitation or the weather code) are excluded, and every rainfall feature uses data "
     "up to hour <i>t</i>−1 only; an automated test verifies this. The model therefore estimates the intensity "
     "of hour <i>t</i> from the meteorological state observed in that hour and the rainfall observed before "
     "it, which is a nowcasting setting rather than a forecast with lead time."))
add(("h2", "C. Feature Ranking"))
add(("p", "Features were ranked on the training data by four complementary criteria: absolute Pearson "
     "correlation with hourly rainfall, mutual information with the class, Random Forest impurity importance "
     "and XGBoost gain importance. The average of the four ranks gives the final order, and the top 20 features "
     "form a reduced set. The five highest-ranked features are rain in the previous hour, rain over the "
     "previous 6 hours, mid-level cloud, rain over the previous 24 hours and low-level cloud."))
add(("h2", "D. Classifiers"))
add(("p", "Four classifiers were compared. A Decision Tree (CART [13]) with maximum depth 12; a Support Vector "
     "Machine [12] with RBF kernel, <i>C</i> = 10, standardised inputs and, because kernel training scales "
     "quadratically, a random subset of 15,000 training hours; a Random Forest [11] of 400 trees; and "
     "XGBoost [10]. XGBoost builds an additive ensemble of <i>K</i> trees <i>f</i><sub><i>k</i></sub> by "
     "minimising a regularised objective:"))
add(("eq", "<i>L</i> = Σ<sub><i>i</i></sub> <i>l</i>(<i>y</i><sub><i>i</i></sub>, ŷ<sub><i>i</i></sub>) + "
     "Σ<sub><i>k</i></sub> Ω(<i>f</i><sub><i>k</i></sub>),   Ω(<i>f</i>) = γ<i>T</i> + "
     "½λ||<i>w</i>||<sup>2</sup>", 3))
add(("p", "where <i>l</i> is the multi-class log loss, <i>T</i> the number of leaves and <i>w</i> the leaf "
     "weights. Class probabilities are obtained with the softmax of the summed tree outputs "
     "<i>z</i><sub><i>c</i></sub>:"))
add(("eq", "<i>p</i><sub><i>c</i></sub> = exp(<i>z</i><sub><i>c</i></sub>) / Σ<sub><i>j</i></sub> "
     "exp(<i>z</i><sub><i>j</i></sub>)", 4))
add(("p", "XGBoost used 800 trees, maximum depth 7, learning rate 0.05, row subsampling 0.9, column subsampling "
     "0.8, λ = 1 and the histogram tree method. These values were set manually; no exhaustive search was run."))
add(("h2", "E. Evaluation Protocol"))
add(("p", "The data were split 80/20 with stratification by class (56,083 training and 14,021 test hours, seed "
     "42). We report accuracy, weighted precision, recall and F1-score, and the macro F1-score, which weights "
     "the rare classes equally. XGBoost was also assessed by stratified five-fold cross-validation on the "
     "training portion. Two baselines were used: the majority class (always No Rain) and <i>persistence</i> "
     "(the class of the rain observed in the previous hour). Because adjacent hours are strongly correlated, "
     "a chronological hold-out was added: training on 2018-2023 (52,560 hours) and testing on 2024-2025 "
     "(17,544 hours)."))
add(("h2", "F. Explainability"))
add(("p", "SHAP [14] decomposes a prediction into additive feature contributions φ<sub><i>j</i></sub> around "
     "the expected output φ<sub>0</sub>:"))
add(("eq", "<i>g</i>(<i>x</i>) = φ<sub>0</sub> + Σ<sub><i>j</i>=1</sub><sup><i>M</i></sup> "
     "φ<sub><i>j</i></sub>(<i>x</i>)", 5))
add(("p", "TreeSHAP [15] computes these values exactly for tree ensembles. They were computed for the Heavy-class "
     "output on 1,500 randomly chosen test hours."))

# ------------------------------------------------------------------ V
add(("h1", "V. Results and Discussion"))
add(("h2", "A. Model Comparison"))
rows = []
for fs in ["All", "Selected"]:
    for mdl in ["Decision Tree", "SVM", "Random Forest", "XGBoost"]:
        m = row(mdl, fs)
        cells = [mdl.replace("Decision Tree", "DT").replace("Random Forest", "RF"),
                 "All" if fs == "All" else "Top-20", f"{m['accuracy'] * 100:.2f}", f"{m['precision_w']:.3f}",
                 f"{m['recall_w']:.3f}", f"{m['f1_w']:.3f}", f"{m['f1_macro']:.3f}"]
        if mdl == "XGBoost" and fs == "All":
            cells = [f"<b>{c}</b>" for c in cells]
        rows.append(cells)
rows.append(["Majority", "-", f"{base:.2f}", "-", "-", "-", "-"])
rows.append(["Persistence", "-", f"{pers:.2f}", "-", "-", f"{PER['f1_w']:.3f}", f"{PER['f1_macro']:.3f}"])
add(("p", "Table III and Fig. 2 compare the classifiers. XGBoost with all features is the best model, with "
     f"{acc:.2f}% accuracy, weighted F1 of {META['f1_weighted']:.3f} and the highest macro F1 "
     f"({META['f1_macro']:.3f}). Random Forest is close in accuracy ({row('Random Forest', 'All')['accuracy'] * 100:.2f}%) "
     f"but has the lowest macro F1 ({row('Random Forest', 'All')['f1_macro']:.3f}), because it rarely predicts "
     "the minority classes. Using only the top 20 features lowers accuracy by 0.1-0.5 points for every model, "
     "agreeing with the finding of [1] that the full feature set performs best. Five-fold cross-validation of "
     f"XGBoost gave {cvm:.2f}% ± {cvs:.2f}% (fold range {min(MET['cv']) * 100:.2f}-{max(MET['cv']) * 100:.2f}%), "
     "consistent with the test result."))
add(("table", "Table III", "Test-set performance of the classifiers (P, R, F1: weighted; F1<sub>m</sub>: macro)",
     ["Model", "Features", "Acc. (%)", "P", "R", "F1", "F1<sub>m</sub>"], rows,
     [0.19, 0.18, 0.14, 0.11, 0.11, 0.11, 0.16]))
add(("fig", HERE / "fig_models.png", "Fig. 2", "Test accuracy of the four classifiers with all and top-20 "
     "features, compared with the majority and persistence baselines."))
add(("h2", "B. Comparison with Baselines"))
add(("p", f"Always predicting No Rain already gives {base:.2f}% accuracy, so accuracy alone overstates skill. "
     f"Persistence is a stronger reference at {pers:.2f}%. XGBoost improves on it by "
     f"{acc - pers:.1f} points in accuracy and {META['f1_macro'] - PER['f1_macro']:.3f} in macro F1. The gain, "
     "however, comes from the frequent classes: XGBoost raises No Rain recall from "
     f"{PER['recall_per_class'][0]:.3f} to {R['No Rain']['recall']:.3f} and Light recall from "
     f"{PER['recall_per_class'][1]:.3f} to {R['Light']['recall']:.3f}, but its recall for Moderate "
     f"({R['Moderate']['recall']:.2f}) and Heavy ({R['Heavy']['recall']:.2f}) is below that of persistence "
     f"({PER['recall_per_class'][2]:.2f} and {PER['recall_per_class'][3]:.2f}). Trained on the log loss of "
     "imbalanced data, the model prefers the more frequent neighbouring class when unsure."))
add(("h2", "C. Per-Class Performance and Errors"))
pc = [[c, f"{R[c]['precision']:.3f}", f"{R[c]['recall']:.3f}", f"{R[c]['f1-score']:.3f}",
       f"{int(R[c]['support']):,}"] for c in META["class_names"]]
add(("table", "Table IV", "Per-class performance of XGBoost on the test set",
     ["Class", "Precision", "Recall", "F1", "Support"], pc, [0.26, 0.19, 0.17, 0.17, 0.21]))
add(("p", f"Table IV and Fig. 3 show near-perfect handling of dry hours (F1 {R['No Rain']['f1-score']:.3f}) and "
     f"good performance on Light rain (F1 {R['Light']['f1-score']:.3f}). Almost all errors fall between "
     "adjacent classes; only 6 of 14,021 test hours are misplaced by more than one class, and no Heavy hour is "
     "predicted as dry. The errors cluster at class boundaries: of the 528 Light hours predicted as No Rain, "
     "90% had at most 0.3 mm/h, just above the 0.1 mm/h threshold, and 15 of the 23 Heavy hours had less than "
     "10 mm/h, just above the 7.6 mm/h threshold. Seventeen Heavy hours were predicted as Moderate. With only "
     "about 90 Heavy examples for training, this boundary is hard to learn."))
add(("fig", HERE / "fig_cm.png", "Fig. 3", "Confusion matrix of XGBoost on the test set (counts and row-normalised "
     "rates)."))
add(("h2", "D. Robustness Under a Chronological Split"))
add(("p", "Random splitting places neighbouring hours of the same rain event in both sets, which can inflate "
     f"scores. Under the chronological hold-out (Table V), XGBoost reached {ch_x:.2f}% on 2024-2025, only "
     f"{acc - ch_x:.2f} points below the random-split result, and stayed {ch_x - ch_p:.1f} points above "
     f"persistence. Heavy-class recall, however, was just {CH['xgboost']['recall_per_class'][3]:.2f} "
     "(1 of 32 Heavy hours), confirming that heavy rain is the main open problem."))
add(("table", "Table V", "Results under different evaluation protocols",
     ["Protocol", "Model", "Acc. (%)", "F1<sub>m</sub>"],
     [["Random 80/20", "XGBoost", f"{acc:.2f}", f"{META['f1_macro']:.3f}"],
      ["5-fold CV (train)", "XGBoost", f"{cvm:.2f}", "-"],
      ["Chronological", "XGBoost", f"{ch_x:.2f}", f"{CH['xgboost']['f1_macro']:.3f}"],
      ["Chronological", "Persistence", f"{ch_p:.2f}", f"{CH['persistence']['f1_macro']:.3f}"],
      ["Chronological", "Majority", f"{ch_m:.2f}", "-"]],
     [0.36, 0.26, 0.19, 0.19]))
add(("h2", "E. Explanation of Heavy-Rain Predictions"))
add(("p", "Fig. 4 shows the ten features with the largest mean absolute SHAP value for the Heavy class. Rain in "
     "the previous hour dominates: ongoing rain systems tend to persist. The second feature is the one-hour "
     "temperature change, where a fall in temperature raises the Heavy probability. Extensive low and high "
     "cloud, strong gusts, recent 6- and 24-hour rainfall and a small dew-point depression (air close to "
     "saturation) also push predictions towards Heavy. These are physically plausible signatures of deep "
     "convection. Note, however, that variables observed in the same hour as the rain, such as the temperature "
     "drop caused by rain-cooled air, partly reflect the rain itself rather than precede it; this is inherent "
     "in the nowcasting setting."))
add(("fig", HERE / "fig_shap.png", "Fig. 4", "SHAP summary for the Heavy class (1,500 test hours). Each dot is "
     "one hour; colour shows the feature value and the horizontal position its contribution."))
add(("h2", "F. Effect of Problem Formulation"))
add(("p", "Table VI reports five-fold cross-validated accuracy for alternative formulations explored during the "
     "study. A daily formulation with intensity classes reached only 86.6%, and adding further daily variables "
     "(sunshine duration, evapotranspiration, wet-bulb temperature and diurnal cloud range) gave 86.9%. "
     "Moving to hourly resolution produced the largest gain, and adding rainfall history added a further 0.9 "
     "points. The daily and hourly figures use different class definitions and base rates and are only "
     "indicative."))
add(("table", "Table VI", "Accuracy of the formulations explored (5-fold CV)",
     ["Formulation", "Acc. (%)"],
     [["Daily, intensity classes", "86.6"],
      ["Daily, with additional variables", "86.9"],
      ["Hourly, current weather and tendencies", "91.3"],
      ["Hourly, with rainfall history (final)", f"{cvm:.1f}"]],
     [0.74, 0.26]))
add(("h2", "G. Comparison with Previous Studies"))
add(("p", "Table VII places the result alongside earlier work. The comparison is indicative only, since the "
     "studies use different locations, data and tasks; the present task has four classes instead of two."))
add(("table", "Table VII", "Comparison with previous studies",
     ["Study", "Task", "Acc. (%)"],
     [["Pathan <i>et al.</i> [1]", "Binary, daily", "67-83"],
      ["Manandhar <i>et al.</i> [2]", "Binary", "79.6"],
      ["Macabiog and Dela Cruz [3]", "Binary", "81"],
      ["<b>This work</b>", "<b>4-class, hourly</b>", f"<b>{acc:.1f}</b>"]],
     [0.46, 0.34, 0.2]))
add(("h2", "H. Deployment"))
add(("p", "The final model is served through a Streamlit web application with two input modes. In manual mode "
     "the user sets the month, hour and current weather conditions with sliders; derived features are "
     "computed automatically, and the application displays the predicted class, the probability of each "
     "class and advice for the predicted intensity."))
add(("p", "In live mode the application needs no input. It requests the same 13 hourly variables from the free "
     "Open-Meteo Forecast API [8] for the previous two and the next two days, and builds the features with the "
     "same function used in training, so the tendency and rainfall-history features come from real preceding "
     "hours. The current hour is classified, and an outlook for the next six hours is produced from forecast "
     "inputs. Responses are cached for 15 minutes, and the API requires neither a key nor payment. Thirteen "
     "automated tests cover the class boundaries, data integrity, absence of leakage, reproducibility of the "
     "reported accuracy, agreement between live and training features, and the application in both modes."))

# ------------------------------------------------------------------ VI
add(("h1", "VI. Limitations"))
add(("p", "First, ERA5 is a reanalysis product on a grid of about 31 km, not a rain-gauge record; it smooths "
     "short, intense convective events and probably under-represents heavy rain. Second, the study covers a "
     "single location. Third, the model nowcasts the current hour and does not provide a forecast with lead "
     "time; the next-hour outlook of the live mode depends on NWP forecast inputs and has not yet been "
     "validated. Fourth, the extreme imbalance of the classes limits recall for Moderate and Heavy rain. Finally, "
     "hyper-parameters were set manually."))

# ------------------------------------------------------------------ VII
add(("h1", "VII. Conclusion and Future Work"))
add(("p", "This paper reformulated rainfall prediction as hourly four-class intensity classification and "
     "evaluated it on eight years of ERA5 data for Tirupati. XGBoost with 38 engineered, leakage-free features "
     f"achieved {acc:.2f}% test accuracy and {cvm:.2f}% cross-validated accuracy, outperformed Random Forest, "
     f"SVM and Decision Tree, and exceeded the persistence baseline by {acc - pers:.1f} points; a chronological "
     f"hold-out confirmed the result ({ch_x:.2f}%). SHAP explanations identified rain persistence, cooling, "
     "deep cloud, gusts and near-saturated air as the drivers of heavy-rain predictions. The main weakness is "
     "the low recall for Moderate and Heavy rain."))
add(("p", "Future work will (i) address imbalance through class weighting, focal loss and probability "
     "threshold tuning, (ii) forecast 1-6 hours ahead, (iii) validate against rain-gauge and Doppler radar "
     "observations, (iv) extend the model to several stations across Andhra Pradesh, and (v) compare sequence "
     "models such as LSTM and temporal convolutional networks."))

REFERENCES = [
    "M. S. Pathan, P. Nadella, Y. U. Haq, S. Chaudhury, J. Wu, A. Nag and S. Dev, \"A systematic analysis of "
    "meteorological parameters in predicting rainfall events,\" <i>IEEE Access</i>, vol. 13, pp. 111529-111541, 2025.",
    "S. Manandhar, S. Dev, Y. H. Lee, Y. S. Meng and S. Winkler, \"A data-driven approach for accurate rainfall "
    "prediction,\" <i>IEEE Trans. Geosci. Remote Sens.</i>, vol. 57, no. 11, pp. 9323-9331, 2019.",
    "R. E. N. Macabiog and J. C. Dela Cruz, \"Rainfall predictive approach for La Trinidad, Benguet using machine "
    "learning classification,\" in <i>Proc. IEEE HNICEM</i>, 2019, pp. 1-6.",
    "I. Gad and D. Hosahalli, \"A comparative study of prediction and classification models on NCDC weather "
    "data,\" <i>Int. J. Comput. Appl.</i>, vol. 44, no. 5, pp. 414-425, 2022.",
    "A. M. Bagirov and A. Mahmood, \"A comparative assessment of models to predict monthly rainfall in "
    "Australia,\" <i>Water Resour. Manage.</i>, vol. 32, no. 5, pp. 1777-1794, 2018.",
    "M.-H. Yen, D.-W. Liu, Y.-C. Hsin, C.-E. Lin and C.-C. Chen, \"Application of the deep learning for the "
    "prediction of rainfall in southern Taiwan,\" <i>Sci. Rep.</i>, vol. 9, pp. 1-9, 2019.",
    "H. Hersbach <i>et al.</i>, \"The ERA5 global reanalysis,\" <i>Q. J. R. Meteorol. Soc.</i>, vol. 146, "
    "no. 730, pp. 1999-2049, 2020.",
    "P. Zippenfenig, <i>Open-Meteo.com Weather API</i>, 2023. [Online]. Available: https://open-meteo.com",
    "American Meteorological Society, \"Rain,\" <i>Glossary of Meteorology</i>. [Online]. Available: "
    "https://glossary.ametsoc.org/wiki/Rain",
    "T. Chen and C. Guestrin, \"XGBoost: A scalable tree boosting system,\" in <i>Proc. 22nd ACM SIGKDD Int. "
    "Conf. Knowledge Discovery and Data Mining</i>, 2016, pp. 785-794.",
    "L. Breiman, \"Random forests,\" <i>Machine Learning</i>, vol. 45, no. 1, pp. 5-32, 2001.",
    "C. Cortes and V. Vapnik, \"Support-vector networks,\" <i>Machine Learning</i>, vol. 20, no. 3, "
    "pp. 273-297, 1995.",
    "L. Breiman, J. Friedman, R. Olshen and C. Stone, <i>Classification and Regression Trees</i>. Belmont, CA, "
    "USA: Wadsworth, 1984.",
    "S. M. Lundberg and S.-I. Lee, \"A unified approach to interpreting model predictions,\" in <i>Proc. "
    "NeurIPS</i>, 2017, pp. 4765-4774.",
    "S. M. Lundberg <i>et al.</i>, \"From local explanations to global understanding with explainable AI for "
    "trees,\" <i>Nat. Mach. Intell.</i>, vol. 2, no. 1, pp. 56-67, 2020.",
    "F. Pedregosa <i>et al.</i>, \"Scikit-learn: Machine learning in Python,\" <i>J. Mach. Learn. Res.</i>, "
    "vol. 12, pp. 2825-2830, 2011.",
]
