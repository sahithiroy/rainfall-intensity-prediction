"""Report content (shared by the Word and PDF renderers).

Block types:
  ("h1", title)            chapter (new page)        ("h2", title) / ("h3", title)
  ("p", text)              paragraph; **bold** allowed
  ("bullets", [..])        ("numbered", [..])
  ("table", caption, header, rows, col_ratios)
  ("figure", file, caption, width_in)
  ("code", text)           ("eq", text)              ("pagebreak",)
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs"
META = json.load(open(ROOT / "models" / "meta.json"))
MET = json.load(open(OUT / "metrics.json"))
RANK = pd.read_csv(OUT / "feature_ranking.csv", index_col=0)
pct = lambda v: f"{v * 100:.2f}%"

TITLE = "MACHINE LEARNING-BASED RAINFALL INTENSITY PREDICTION USING METEOROLOGICAL PARAMETERS"
STUDENTS = [("S. Meghana", "23BFA05418"), ("J. Janaki", "24BFA05L36"),
            ("V. Yagna Sri", "23BFA05448"), ("T. Jyothsna Priya", "23BFA05438")]
COLLEGE = "SRI VENKATESWARA COLLEGE OF ENGINEERING"
COLLEGE2 = "(Autonomous)  Tirupati, Andhra Pradesh"
DEPT = "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING"
YEAR = "2026-2027"

acc, cv, base = META["test_accuracy"], META["cv_accuracy_mean"], META["baseline_accuracy"]
comp = MET["comparison"]
rep = MET["xgb_report"]
row = lambda m, fs: next(r for r in comp if r["model"] == m and r["features"] == fs)

# ---------------------------------------------------------------------------- front matter
CERTIFICATE = [
    f"This is to certify that the project report entitled **\"{TITLE.title()}\"** is a bonafide record of the work "
    f"carried out by",
    "__STUDENTS__",
    "in partial fulfilment of the requirements for the award of the degree of **Bachelor of Technology** in "
    f"**Computer Science and Engineering** of {COLLEGE.title()}, Tirupati, during the academic year {YEAR}. "
    "The results embodied in this report have not been submitted to any other university or institution for the "
    "award of any degree or diploma.",
]
DECLARATION = (
    f"We hereby declare that the project report entitled **\"{TITLE.title()}\"** submitted to the Department of "
    f"Computer Science and Engineering, {COLLEGE.title()}, Tirupati, in partial fulfilment of the requirements "
    "for the award of the degree of Bachelor of Technology, is a record of original work done by us under the "
    "guidance of our project guide. The work has not been submitted, in part or in full, to any other university "
    "or institution for the award of any degree or diploma.")
ACK = [
    "We express our sincere gratitude to our project guide, ______________________, for continuous guidance, "
    "valuable suggestions and encouragement throughout this project.",
    "We thank our project coordinator, ______________________, for organising the reviews and for timely feedback.",
    "We are grateful to the Head of the Department of Computer Science and Engineering for providing the "
    "facilities and a supportive environment for carrying out this work.",
    "We thank the Principal and the Management of Sri Venkateswara College of Engineering, Tirupati, for "
    "providing the infrastructure and resources needed for the project.",
    "We also acknowledge the open-data providers ECMWF (ERA5 reanalysis) and Open-Meteo, and the developers of "
    "the open-source libraries used in this work.",
    "Finally, we thank our parents, friends and all the faculty and staff who helped us directly or indirectly.",
]
ABSTRACT = [
    "Accurate rainfall information is important for agriculture, irrigation planning, flood warning and "
    "water-resource management. Most machine-learning studies on rainfall, including the base paper of this "
    "project (Pathan et al., IEEE Access, 2025), only predict whether it will rain. Knowing **how heavily** it "
    "will rain is far more useful in practice, because light rain helps crops while heavy rain causes "
    "waterlogging and flash floods.",
    "This project predicts **rainfall intensity**, the rain rate in millimetres per hour, in four classes: "
    "No Rain (< 0.1 mm/h), Light (0.1-2.5 mm/h), Moderate (2.5-7.6 mm/h) and Heavy (> 7.6 mm/h). Eight years "
    f"(2018-2025) of hourly meteorological data for Tirupati ({META['n_hours']:,} hours) were collected from the "
    "ERA5 reanalysis through the Open-Meteo Historical Weather API. The parameters are temperature, relative "
    "humidity, dew point, sea-level pressure, total, low, mid and high cloud cover, wind speed, gusts and "
    "direction, solar radiation and vapour-pressure deficit. After pre-processing, 38 features were engineered, "
    "including 1- and 3-hour tendencies, cyclic time encodings and the rainfall already observed in earlier "
    "hours. Features were ranked with Pearson correlation, mutual information and tree-based importance.",
    "An **XGBoost** (Extreme Gradient Boosting) classifier was trained and compared with Decision Tree, Support "
    f"Vector Machine and Random Forest. On a held-out test set of 14,021 hours, XGBoost achieved **{pct(acc)} "
    f"accuracy** (weighted F1 = {META['f1_weighted']:.3f}), with {pct(cv)} mean accuracy in 5-fold "
    f"cross-validation. A trivial model that always predicts \"No Rain\" would score {pct(base)}, so XGBoost "
    "removes 56% of that rule's errors. SHAP values were used to explain the predictions, and a Streamlit web "
    "application was built so that farmers and planners can obtain predictions interactively. The study also "
    "shows honestly that the rare Heavy class remains difficult and identifies how this can be improved.",
    "**Keywords:** rainfall intensity, XGBoost, meteorological parameters, feature selection, machine learning, "
    "ERA5, explainable AI, Streamlit.",
]

# ---------------------------------------------------------------------------- chapters
B = []
add = B.append

# ======================= CHAPTER 1
add(("h1", "INTRODUCTION"))
add(("h2", "1.1 Overview"))
add(("p", "Rainfall is one of the most important weather phenomena for human activity. It determines crop yield, "
     "refills reservoirs and groundwater, and, when excessive, causes floods, landslides and disruption of "
     "transport. In India about half of the net sown area is rain-fed, so the timing and the amount of rain "
     "directly affect the livelihood of farmers. The Tirupati region of Andhra Pradesh receives rain from both "
     "the south-west (June-September) and the north-east (October-December) monsoons, and is also exposed to "
     "cyclonic systems from the Bay of Bengal, which makes its rainfall highly variable."))
add(("p", "Numerical weather prediction (NWP) models used by meteorological agencies solve the physical equations "
     "of the atmosphere on supercomputers. They are accurate but expensive, and their output is not always "
     "available at the local scale or in a form that ordinary users can act on. Machine learning (ML) offers a "
     "complementary, data-driven approach: an algorithm learns the relationship between observed "
     "meteorological parameters and rainfall directly from historical data, and can then make predictions "
     "cheaply on an ordinary computer."))
add(("p", "This project builds such a data-driven system. Instead of the usual binary question \"will it rain?\", "
     "it answers the more useful question \"**how heavily** is it raining?\" by classifying the hourly rain rate "
     "into four intensity classes, using the XGBoost algorithm."))
add(("h2", "1.2 Motivation"))
add(("bullets", [
    "**Agriculture:** spraying pesticide or fertiliser before moderate or heavy rain wastes money and pollutes "
    "water bodies; irrigation before heavy rain is wasted.",
    "**Disaster management:** heavy-rain hours cause urban flooding, overflowing tanks and landslides on the "
    "Tirumala ghat roads; early identification helps local authorities.",
    "**Water resources:** inflow into tanks and reservoirs depends on rainfall intensity, not just occurrence.",
    "**Research gap:** most ML rainfall studies stop at a yes/no prediction and give little insight into "
    "which parameters drive the result.",
]))
add(("h2", "1.3 Problem Statement"))
add(("p", "Given the meteorological parameters observed at Tirupati in a particular hour, together with those of "
     "the preceding hours, predict the rainfall intensity class of that hour (No Rain, Light, Moderate or "
     "Heavy) as accurately as possible, identify which parameters contribute most to the prediction, and make "
     "the trained model usable through a simple interface."))
add(("h2", "1.4 Objectives"))
add(("numbered", [
    "To collect multi-year hourly meteorological data for the Tirupati region.",
    "To pre-process the data by handling missing values and outliers, and to engineer informative features.",
    "To define rainfall intensity classes based on standard rain-rate categories.",
    "To identify significant meteorological parameters using feature-selection techniques.",
    "To build an XGBoost classifier with the highest accuracy achievable without data leakage.",
    "To compare XGBoost with Decision Tree, Support Vector Machine and Random Forest using accuracy, precision, "
    "recall and F1-score.",
    "To explain predictions using SHAP and to deploy the model in a Streamlit web application.",
]))
add(("h2", "1.5 Scope of the Project"))
add(("p", "The system covers a single location (Tirupati, 13.63 N, 79.42 E) and the period 2018-2025 at hourly "
     "resolution. It classifies the intensity of rainfall in the current hour from parameters observed in that "
     "hour and in the preceding hours, which corresponds to short-range forecasting (nowcasting). Multi-day "
     "forecasting, other locations and the use of radar or satellite imagery are outside the present scope and "
     "are discussed as future enhancements."))
add(("h2", "1.6 Organisation of the Report"))
add(("p", "Chapter 2 reviews related work. Chapter 3 analyses the existing system and presents the proposed "
     "system and its feasibility. Chapter 4 lists the requirements. Chapter 5 describes the system design "
     "including the architecture and UML diagrams. Chapter 6 explains the implementation, the modules and the "
     "algorithms. Chapter 7 covers testing. Chapter 8 presents and discusses the experimental results. Chapter 9 "
     "concludes the report and outlines future enhancements. The appendix contains the source code."))

# ======================= CHAPTER 2
add(("h1", "LITERATURE SURVEY"))
add(("p", "This chapter reviews research on machine-learning-based rainfall prediction that is relevant to the "
     "project. For each work the method, data, findings and limitations are summarised."))
lit = [
    ("2.1 Pathan et al., \"A Systematic Analysis of Meteorological Parameters in Predicting Rainfall Events\", "
     "IEEE Access, 2025 (base paper)",
     "The authors analysed five years (2015-2020) of NOAA daily weather data from three stations: Alpena (USA), "
     "Beauceville (Canada) and Dublin (Ireland). Precipitation above 0.1 inch per day was treated as a rain "
     "event, which turns the task into binary classification. Pearson correlation and LASSO regression were used "
     "to study the importance of each parameter; wind-related features (WSF2, WSF5, WSFG) showed the strongest "
     "positive correlation with rainfall, while temperature showed weak negative correlation. CART, SVM, KNN, "
     "DNN, LSTM and 1D-ConvNet models were compared on an 80/20 split, with accuracies of 67-83% and weighted "
     "precision and recall mostly around 0.5-0.6. Models trained on all features generally performed better "
     "than those trained on reduced feature sets. **Limitations:** binary output only; no humidity, pressure or "
     "cloud cover in the data; small datasets (up to 11 features and about 2,000 daily rows); no explanation "
     "of individual predictions and no usable application."),
    ("2.2 Manandhar et al., \"A Data-Driven Approach for Accurate Rainfall Prediction\", IEEE Transactions on "
     "Geoscience and Remote Sensing, 2019",
     "Using four years (2012-2015) of data from a weather station in Singapore, the authors studied dew point, "
     "solar radiation, precipitable water vapour (PWV), temperature and relative humidity. Correlation analysis "
     "showed that PWV, solar radiation and seasonal and diurnal features are important. With an optimal feature "
     "set, the ML classifier achieved 79.6% accuracy. The study shows the value of moisture and radiation "
     "variables and of time-of-day features, which are also used in this project."),
    ("2.3 Macabiog and Dela Cruz, \"Rainfall Predictive Approach for La Trinidad, Benguet using Machine Learning "
     "Classification\", IEEE HNICEM, 2019",
     "LDA, CART, Gaussian SVM, ANN and coarse KNN were compared for predicting rainfall occurrence. Coarse KNN "
     "achieved the best accuracy of 81%, and temperature, cloud amount, atmospheric pressure and sea-surface "
     "conditions were found to influence rainfall. The work is again binary and site-specific."),
    ("2.4 Gad and Hosahalli, \"A Comparative Study of Prediction and Classification Models on NCDC Weather "
     "Data\", International Journal of Computers and Applications, 2022",
     "Linear regression, SVM, CART, KNN, Random Forest, LDA, XGBoost and ANN were compared for predicting and "
     "classifying weather states. Tree-based ensembles and XGBoost were among the best-performing models, "
     "which motivates the choice of XGBoost in this project."),
    ("2.5 Bagirov and Mahmood, \"A Comparative Assessment of Models to Predict Monthly Rainfall in Australia\", "
     "Water Resources Management, 2018",
     "SVR, MLR, KNN and ANN were evaluated on rainfall from 24 geographically diverse Australian stations over "
     "1970-2014. SVM and ANN gave the most accurate predictions because they capture non-linear relationships. "
     "The study works at monthly resolution and is therefore not suited to short-range intensity prediction."),
    ("2.6 Yen et al., \"Application of the Deep Learning for the Prediction of Rainfall in Southern Taiwan\", "
     "Scientific Reports, 2019",
     "Echo State Networks (ESN) and Deep ESN were applied to find the factors triggering rainfall. By removing "
     "one input at a time, pressure and humidity were found to have the highest influence on rainfall "
     "prediction. This supports including both parameters, which were missing in the base paper."),
    ("2.7 Chen and Guestrin, \"XGBoost: A Scalable Tree Boosting System\", ACM SIGKDD, 2016",
     "This paper introduced XGBoost, a regularised gradient-boosting framework with sparsity-aware split "
     "finding, a weighted quantile sketch and cache-aware block structures. XGBoost has since become one of the "
     "most successful algorithms for tabular data and is the core algorithm of this project."),
    ("2.8 Lundberg and Lee, \"A Unified Approach to Interpreting Model Predictions\", NeurIPS, 2017",
     "SHAP (SHapley Additive exPlanations) assigns each feature an importance value for a particular prediction "
     "based on cooperative game theory. TreeSHAP computes these values exactly and efficiently for tree "
     "ensembles. It is used in this project to explain heavy-rain predictions."),
]
for h, t in lit:
    add(("h3", h)); add(("p", t))
add(("table", "Table 2.1: Summary of the literature survey",
     ["Work", "Method", "Data", "Key finding / gap"],
     [["Pathan et al. 2025", "Correlation, LASSO; CART, SVM, KNN, DNN, LSTM, 1D-CNN", "NOAA daily, 3 stations, 5 yrs",
       "Wind most important; binary; 67-83%"],
      ["Manandhar et al. 2019", "Feature study + ML classifier", "Singapore station, 4 yrs", "PWV, radiation key; 79.6%"],
      ["Macabiog & Dela Cruz 2019", "LDA, CART, SVM, ANN, KNN", "La Trinidad, Philippines", "KNN best, 81%; binary"],
      ["Gad & Hosahalli 2022", "LR, SVM, CART, KNN, RF, XGBoost, ANN", "NCDC data", "Ensembles / XGBoost strong"],
      ["Bagirov & Mahmood 2018", "SVR, MLR, KNN, ANN", "24 Australian stations", "Monthly only"],
      ["Yen et al. 2019", "ESN, DeepESN", "Southern Taiwan", "Pressure, humidity most influential"]],
     [1.6, 2.4, 1.8, 2.2]))
add(("h2", "2.9 Research Gap"))
add(("p", "The survey shows that (i) most studies predict only rain occurrence, not intensity; (ii) several "
     "influential parameters (humidity, pressure, cloud cover) are often missing; (iii) short-term tendencies "
     "and recent rainfall are rarely used; (iv) model decisions are seldom explained; and (v) results are not "
     "delivered through a usable tool. This project addresses all five points."))

# ======================= CHAPTER 3
add(("h1", "SYSTEM ANALYSIS"))
add(("h2", "3.1 Existing System"))
add(("p", "The existing system, represented by the base paper, collects daily summaries from NOAA weather "
     "stations, removes rows with missing values, converts precipitation into a binary rain/no-rain label using "
     "a 0.1-inch threshold, studies feature correlation and LASSO importance, and trains several ML and deep "
     "learning classifiers on an 80/20 split. Performance is reported using accuracy and weighted precision, "
     "recall and F1-score."))
add(("h2", "3.2 Drawbacks of the Existing System"))
add(("bullets", [
    "**Binary output:** it predicts whether it rains but not how heavily, which limits practical use.",
    "**Limited parameters:** the datasets contain only 3-11 features, mostly temperature and wind; humidity, "
    "pressure and cloud cover, which are physically linked to rain, are absent.",
    "**Small and incomplete data:** daily data over five years; the Canada dataset lost 35% of its rows to "
    "missing values.",
    "**Moderate performance:** accuracies of 67-83% with precision and recall around 0.5-0.6.",
    "**No explainability or interface:** there is no explanation of individual predictions and no application "
    "for end users.",
]))
add(("h2", "3.3 Proposed System"))
add(("p", "The proposed system predicts the hourly **rainfall intensity** class using XGBoost. It uses eight years "
     "of hourly ERA5 data for Tirupati with 14 raw parameters, including humidity, dew point, pressure and four "
     "cloud-cover variables, from which 38 features are engineered. Features are ranked with four different "
     "methods, four classifiers are compared on both the full and the selected feature sets, predictions are "
     "explained with SHAP, and the final model is deployed in a Streamlit web application."))
add(("h2", "3.4 Advantages of the Proposed System"))
add(("bullets", [
    "Four-class intensity output that supports concrete decisions (spray, irrigate, secure harvest).",
    "Richer and physically meaningful parameters, plus tendency and persistence features.",
    f"Higher accuracy ({pct(acc)}) on a harder four-class task, validated by 5-fold cross-validation.",
    "Strict prevention of data leakage: the rain of the hour being predicted is never an input.",
    "Explainable predictions through feature importance and SHAP.",
    "A free and reproducible data source (no API key) and an easy-to-use web interface.",
]))
add(("h2", "3.5 Feasibility Study"))
add(("h3", "3.5.1 Technical Feasibility"))
add(("p", "All components are open-source Python libraries that run on an ordinary laptop. The full training "
     "pipeline completes in about seven minutes on a standard CPU, and a prediction takes milliseconds. The data "
     "is available through a public API. The project is therefore technically feasible."))
add(("h3", "3.5.2 Economic Feasibility"))
add(("p", "No paid software, data or hardware is required: Python, the libraries, the Open-Meteo API and ERA5 "
     "data are free. The only cost is the development effort of the team. The project is economically "
     "feasible."))
add(("h3", "3.5.3 Operational Feasibility"))
add(("p", "The Streamlit application runs in any web browser. Users either move sliders or switch to live mode, "
     "which fills in the current weather automatically, and immediately see the predicted class, its "
     "probability and practical advice, so no technical knowledge is needed. The project "
     "is operationally feasible."))

# ======================= CHAPTER 4
add(("h1", "SYSTEM REQUIREMENTS"))
add(("h2", "4.1 Hardware Requirements"))
add(("table", "Table 4.1: Hardware requirements", ["Component", "Minimum", "Recommended"],
     [["Processor", "Intel Core i3 / AMD Ryzen 3", "Intel Core i5 / AMD Ryzen 5 or above"],
      ["RAM", "8 GB", "16 GB"], ["Storage", "5 GB free", "10 GB free (SSD)"],
      ["Network", "Internet connection for data download and live mode", "Broadband"]], [1.5, 2.5, 3.0]))
add(("h2", "4.2 Software Requirements"))
add(("table", "Table 4.2: Software requirements", ["Software", "Version / details"],
     [["Operating system", "Windows 10/11, Linux or macOS"], ["Language", "Python 3.10 or above (Anaconda distribution)"],
      ["Data handling", "pandas 2.x, NumPy"], ["Machine learning", "scikit-learn 1.3+, XGBoost 2.0+"],
      ["Explainability", "SHAP 0.44+"], ["Visualisation", "Matplotlib, Seaborn"],
      ["Web framework", "Streamlit 1.30+"],
      ["Live weather data", "Open-Meteo Forecast API (free, no API key or registration)"], ["Testing", "pytest"],
      ["IDE", "Visual Studio Code / Jupyter Notebook"], ["Browser", "Chrome, Edge or Firefox"]], [2.0, 5.0]))
add(("h2", "4.3 Functional Requirements"))
add(("numbered", [
    "The system shall download hourly meteorological data for the specified location and period.",
    "The system shall clean the data and derive the engineered features.",
    "The system shall label each hour with one of four rainfall-intensity classes.",
    "The system shall rank features and train XGBoost, Decision Tree, SVM and Random Forest models.",
    "The system shall report accuracy, precision, recall, F1-score, confusion matrix and cross-validation results.",
    "The system shall save the best model and load it in the web application.",
    "The web application shall accept weather inputs and display the predicted class, class probabilities "
    "and advice.",
    "In live mode, the web application shall fetch the current weather for Tirupati from the Open-Meteo "
    "Forecast API, build the features with the same code used in training, and display the predicted class "
    "for the current hour and the next six hours, together with the weather values used.",
]))
add(("h2", "4.4 Non-Functional Requirements"))
add(("bullets", [
    "**Performance:** a prediction shall be returned in under one second.",
    "**Accuracy:** the model shall clearly outperform the majority-class baseline on unseen data.",
    "**Reliability:** results shall be reproducible (fixed random seed) and verified by automated tests.",
    "**Usability:** the interface shall be usable without any programming knowledge.",
    "**Portability:** the system shall run on Windows, Linux and macOS.",
    "**Maintainability:** the code shall be modular, with one script per pipeline stage.",
    "**Availability:** live weather shall be cached for 15 minutes; if the internet or the API is unavailable, "
    "the application shall show a clear message and manual (slider) mode shall keep working.",
    "**Cost:** live mode shall use only free data sources that need no API key or payment.",
]))

# ======================= CHAPTER 5
add(("h1", "SYSTEM DESIGN"))
add(("h2", "5.1 System Architecture"))
add(("p", "The system follows a three-layer architecture (Figure 5.1). The **data layer** downloads, cleans and "
     "transforms the raw weather data. The **model layer** selects features, trains and evaluates the "
     "classifiers and stores the best model. The **presentation layer** is the Streamlit web application "
     "through which the user interacts with the model."))
add(("figure", "architecture.png", "Figure 5.1: System architecture", 6.3))
add(("h2", "5.2 Dataset Design"))
add(("p", "The data is ERA5 reanalysis produced by the European Centre for Medium-Range Weather Forecasts (ECMWF) "
     "and served by the Open-Meteo Historical Weather API. ERA5 combines observations from weather stations, "
     "balloons, aircraft and satellites with a physical model to give gap-free, consistent hourly values on a "
     "0.25-degree grid. Table 5.1 lists the downloaded parameters."))
add(("table", "Table 5.1: Meteorological parameters used", ["Parameter", "Unit", "Description"],
     [["temperature_2m", "deg C", "Air temperature at 2 m"],
      ["relative_humidity_2m", "%", "Relative humidity at 2 m"],
      ["dew_point_2m", "deg C", "Dew-point temperature at 2 m"],
      ["pressure_msl", "hPa", "Mean sea-level pressure"],
      ["cloud_cover (+ low, mid, high)", "%", "Total cloud cover and cover by layer"],
      ["wind_speed_10m", "km/h", "Wind speed at 10 m"],
      ["wind_direction_10m", "degrees", "Wind direction at 10 m"],
      ["wind_gusts_10m", "km/h", "Maximum gust in the hour"],
      ["shortwave_radiation", "W/m2", "Incoming solar radiation"],
      ["vapour_pressure_deficit", "kPa", "Drying power of the air"],
      ["precipitation", "mm", "Rain in the hour (used only to build the target and past-rain features)"]],
     [2.6, 1.0, 3.4]))
add(("p", "The target is the rainfall-intensity class derived from the hourly rain rate, using the rain-rate "
     "categories of the American Meteorological Society (Table 5.2)."))
add(("table", "Table 5.2: Rainfall intensity classes", ["Class", "Name", "Rain rate", "Hours in dataset"],
     [["0", "No Rain", "< 0.1 mm/h", "58,529"], ["1", "Light", "0.1 - 2.5 mm/h", "10,700"],
      ["2", "Moderate", "2.5 - 7.6 mm/h", "762"], ["3", "Heavy", "> 7.6 mm/h", "113"]], [1.0, 1.6, 2.0, 2.0]))
add(("h2", "5.3 UML Diagrams"))
add(("p", "The Unified Modelling Language (UML) is used to describe the structure and behaviour of the system."))
add(("h3", "5.3.1 Use Case Diagram"))
add(("p", "The use case diagram (Figure 5.2) shows two actors and one external system. The **User** (farmer, "
     "planner) enters weather parameters or uses live mode, obtains the predicted intensity and views the "
     "probabilities, the next-hours outlook, advice and evaluation charts. Live mode extends the entry of weather "
     "parameters: the values are filled in from the **Open-Meteo API**, which also supplies the historical data "
     "collected by the **Admin**. The Admin collects data, pre-processes it, selects features and trains and "
     "evaluates models."))
add(("figure", "uml_use_case.png", "Figure 5.2: Use case diagram", 6.3))
add(("h3", "5.3.2 Class Diagram"))
add(("p", "The class diagram (Figure 5.3) shows the main components with their attributes and operations. Data "
     "flows from WeatherDataFetcher through Preprocessor and FeatureSelector to ModelTrainer, which trains the "
     "XGBoostModel and uses the Evaluator. The PredictionApp uses the trained XGBoostModel and, in live mode, the "
     "LiveWeatherClient, which fetches current weather and reuses the Preprocessor's add_features() operation."))
add(("figure", "uml_class.png", "Figure 5.3: Class diagram", 6.3))
add(("h3", "5.3.3 Sequence Diagram"))
add(("p", "The sequence diagram (Figure 5.4) shows the interaction when a user requests a prediction. An alt "
     "fragment shows the two input modes: in manual mode the user moves the sliders; in live mode the UI "
     "requests the past two and next two days of hourly weather from the Open-Meteo API. In both cases the "
     "features are then built with add_features(), the model returns class probabilities and the class, "
     "confidence, advice and next-hours outlook are displayed."))
add(("figure", "uml_sequence.png", "Figure 5.4: Sequence diagram", 6.3))
add(("h3", "5.3.4 Activity Diagram"))
add(("p", "The activity diagram (Figure 5.5) shows the end-to-end workflow, including the loop of training, "
     "evaluation and hyper-parameter tuning until the best model is selected, followed by prediction in the "
     "application, where a decision node chooses between live weather from Open-Meteo and manual slider input."))
add(("figure", "uml_activity.png", "Figure 5.5: Activity diagram", 5.6))

# ======================= CHAPTER 6
add(("h1", "IMPLEMENTATION"))
add(("h2", "6.1 Tools and Technologies"))
add(("table", "Table 6.1: Tools and technologies used", ["Tool", "Purpose in the project"],
     [["Python 3", "Programming language for the whole system"],
      ["Anaconda", "Python distribution and package management"],
      ["Open-Meteo API", "Free REST API: ERA5 historical weather (training) and forecast data (live mode)"],
      ["pandas, NumPy", "Data loading, cleaning, interpolation and feature engineering"],
      ["scikit-learn", "Train/test split, scaling, Decision Tree, SVM, Random Forest, mutual information, "
                       "cross-validation and metrics"],
      ["XGBoost", "Main gradient-boosting classifier"],
      ["SHAP", "Explaining individual predictions"],
      ["Matplotlib, Seaborn", "Charts, heatmaps and confusion matrices"],
      ["Streamlit", "Interactive web application"],
      ["pytest", "Automated testing"],
      ["VS Code / Jupyter", "Development environment"]], [2.0, 5.0]))
add(("h2", "6.2 Module Description"))
mods = [
    ("6.2.1 Data Collection Module (fetch_data.py)",
     "This module sends an HTTP request to the Open-Meteo archive endpoint with the latitude and longitude of "
     "Tirupati, the date range 2018-01-01 to 2025-12-31, the list of 14 hourly variables and the Asia/Kolkata "
     "time zone. The JSON response is converted into a pandas DataFrame and saved as raw_weather_hourly.csv "
     "(70,128 rows). Because the free API is rate-limited, the module retries with increasing waiting times "
     "when it receives HTTP 429 (Too Many Requests)."),
    ("6.2.2 Pre-processing Module (preprocess.py)",
     "Duplicate timestamps are removed and the data is sorted by time. Physically impossible values (for "
     "example humidity outside 0-100%) are set to missing and then filled by linear time interpolation, which "
     "suits weather variables because they change smoothly from hour to hour. Each input feature is clipped to "
     "its 0.5th-99.5th percentile to limit the effect of extreme outliers; the target is never clipped."),
    ("6.2.3 Feature Engineering and Target Creation",
     "Hour and month are encoded with sine and cosine so that, for example, 23:00 is close to 00:00. Wind "
     "direction is converted to sine and cosine components. Dew-point depression (temperature minus dew point) "
     "measures how close the air is to saturation. One- and three-hour changes (tendencies) of pressure, "
     "humidity, cloud cover, low cloud and temperature, plus the one-hour change in gusts, capture approaching "
     "weather systems. Values of humidity, cloud cover and radiation in the previous hour, and the rain observed "
     "in the previous 1, 2 and 3 hours and the sums over the last 6 and 24 hours, provide short-term memory. "
     "Every one of these values is known before the hour being predicted. This step is written as a separate "
     "function, add_features(), so that the live mode of the application builds its features with exactly the "
     "same code as training. Finally, the hourly precipitation is "
     "converted into the four intensity classes. The result is 70,104 rows with 38 features."),
    ("6.2.4 Feature Selection Module",
     "Four ranking methods are applied on the training set only: absolute Pearson correlation with the rain "
     "rate, mutual information (which also captures non-linear dependence), Random Forest impurity importance "
     "and XGBoost gain importance. The average rank across the four methods gives the final ranking, and the top "
     "20 features form the selected feature set."),
    ("6.2.5 Model Training Module (train.py)",
     "The data is split into 80% training and 20% test sets with stratification, so that each class keeps its "
     "proportion, and a fixed random seed (42). Four classifiers are trained on both the full and the selected "
     "feature sets. A StandardScaler fitted on the training data is used for SVM only. Because SVM training "
     "time grows roughly with the square of the number of samples, the SVM is trained on a random sample of "
     "15,000 training rows."),
    ("6.2.6 Evaluation Module",
     "Each model is evaluated on the untouched test set with accuracy, weighted precision, recall and F1-score "
     "and macro F1-score. For the final XGBoost model, a confusion matrix, a per-class report, 5-fold "
     "stratified cross-validation and SHAP explanations are produced. The model is saved as xgb_model.json "
     "together with meta.json, which stores the feature list and the metrics."),
    ("6.2.7 Web Application Module (app.py)",
     "The Streamlit application loads the saved model. The sidebar contains month and hour selectors and sliders "
     "for humidity, temperature, dew point, pressure, the four cloud-cover values, wind speed, gusts, radiation "
     "and recent rainfall. Derived features are computed from these inputs, and the application displays the "
     "predicted class with an icon, the confidence, a bar chart of all class probabilities, practical advice "
     "and the evaluation figures. An input-mode switch at the top of the sidebar selects manual (slider) "
     "input or live input."),
    ("6.2.8 Live Data Module (live.py)",
     "In live mode the application calls the free Open-Meteo Forecast API (api.open-meteo.com/v1/forecast) "
     "with the coordinates of Tirupati, the same 13 hourly weather variables used for training and the "
     "Asia/Kolkata time zone. It requests the past two days and the next two days, so that the tendency and "
     "rain-history features of the current hour are computed from real previous hours rather than from "
     "assumed values. The response is lightly cleaned as in training (invalid values removed and short gaps "
     "interpolated) and passed to add_features(). The row for the current hour is used for the main "
     "prediction, and the following six rows, whose inputs are Open-Meteo forecasts, give an outlook for the "
     "next hours. Results are cached for 15 minutes, a Refresh button fetches new data, and network errors "
     "are reported without stopping the manual mode. The API is free and needs no key or registration."),
]
for h, t in mods:
    add(("h3", h)); add(("p", t))
add(("h2", "6.3 Algorithms"))
add(("h3", "6.3.1 Decision Tree (CART)"))
add(("p", "A decision tree recursively splits the data on the feature and threshold that most reduce impurity. "
     "For classification the Gini impurity of a node with class proportions p_k is used:"))
add(("eq", "Gini = 1 - Σ_k p_k²"))
add(("p", "Trees are easy to interpret but tend to overfit; the maximum depth was limited to 12."))
add(("h3", "6.3.2 Support Vector Machine (SVM)"))
add(("p", "An SVM finds the hyperplane that separates the classes with the maximum margin. With the RBF kernel "
     "K(x, x') = exp(-γ ||x - x'||²) it learns non-linear boundaries. Multi-class problems are solved with a "
     "one-vs-one scheme. The regularisation parameter C = 10 was used, with features standardised to zero mean "
     "and unit variance."))
add(("h3", "6.3.3 Random Forest"))
add(("p", "A Random Forest trains many decision trees, each on a bootstrap sample and a random subset of "
     "features, and predicts by majority vote. Averaging decorrelated trees reduces variance. 400 trees were "
     "used."))
add(("h3", "6.3.4 XGBoost (Extreme Gradient Boosting)"))
add(("p", "XGBoost builds an additive ensemble of K regression trees, ŷ_i = Σ_k f_k(x_i), adding one tree at a "
     "time. Each new tree is fitted to the gradient and Hessian of the loss with respect to the current "
     "predictions, so it corrects the errors of the trees built so far. The regularised objective is:"))
add(("eq", "Obj = Σ_i l(y_i, ŷ_i) + Σ_k Ω(f_k),    Ω(f) = γT + ½ λ Σ_j w_j²"))
add(("p", "Here l is the multi-class log-loss (softmax), T is the number of leaves and w_j are the leaf weights. "
     "The penalty term discourages overly complex trees and reduces overfitting. For a candidate split, the "
     "gain is computed from the sums of gradients G and Hessians H in the left and right children:"))
add(("eq", "Gain = ½ [ G_L²/(H_L+λ) + G_R²/(H_R+λ) - (G_L+G_R)²/(H_L+H_R+λ) ] - γ"))
add(("p", "Additional features of XGBoost are shrinkage (learning rate), row and column subsampling, "
     "histogram-based split finding and built-in handling of missing values. Table 6.2 lists the "
     "hyper-parameters used."))
add(("table", "Table 6.2: XGBoost hyper-parameters", ["Hyper-parameter", "Value", "Meaning"],
     [["n_estimators", "800", "Number of boosting rounds (trees)"], ["max_depth", "7", "Maximum depth of each tree"],
      ["learning_rate", "0.05", "Shrinkage applied to each tree's contribution"],
      ["subsample", "0.9", "Fraction of rows sampled per tree"], ["colsample_bytree", "0.8", "Fraction of features sampled per tree"],
      ["reg_lambda", "1.0", "L2 regularisation on leaf weights"], ["tree_method", "hist", "Histogram-based split finding"],
      ["objective", "multi:softprob", "Softmax probabilities for 4 classes"]], [2.0, 1.4, 3.6]))
add(("h3", "6.3.5 SHAP"))
add(("p", "SHAP explains a prediction as a sum of contributions φ_j of each feature relative to the average "
     "model output, f(x) = φ_0 + Σ_j φ_j. TreeSHAP computes these Shapley values exactly for tree ensembles. "
     "The summary plot of SHAP values for the Heavy class shows which parameters push a prediction towards "
     "heavy rain."))
add(("h2", "6.4 Key Code"))
add(("p", "The core of the training procedure is shown below; the complete source code is given in the "
     "appendix."))
add(("code", """X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

model = XGBClassifier(n_estimators=800, max_depth=7, learning_rate=0.05,
                      subsample=0.9, colsample_bytree=0.8,
                      tree_method="hist", objective="multi:softprob")
model.fit(X_tr, y_tr)

pred = model.predict(X_te)
print(accuracy_score(y_te, pred))          # 0.9278
print(classification_report(y_te, pred))
model.save_model("models/xgb_model.json")"""))

# ======================= CHAPTER 7
add(("h1", "TESTING"))
add(("h2", "7.1 Testing Strategy"))
add(("bullets", [
    "**Unit testing:** individual functions such as the intensity-class conversion are tested with known inputs.",
    "**Data validation testing:** the raw and processed data are checked for completeness, valid ranges, "
    "missing values and absence of target leakage.",
    "**Model testing:** the saved model is checked for valid probability outputs, reproducible accuracy and "
    "sensible behaviour on typical dry and stormy conditions.",
    "**Integration / system testing:** the complete Streamlit application is executed headlessly to confirm "
    "that it runs end to end without errors.",
]))
add(("p", "The tests are automated with **pytest** (tests/test_pipeline.py) and can be re-run at any time with "
     "the command python -m pytest -v tests."))
add(("h2", "7.2 Test Cases"))
add(("table", "Table 7.1: Test cases and results", ["ID", "Test case", "Input", "Expected result", "Status"],
     [["TC01", "Intensity class boundaries", "0, 0.09, 0.1, 2.49, 2.5, 7.59, 7.6, 50 mm/h", "0,0,1,1,2,2,3,3", "Pass"],
      ["TC02", "Raw data completeness", "raw_weather_hourly.csv", "70,128 unique hourly rows", "Pass"],
      ["TC03", "No missing values after pre-processing", "Cleaned dataset", "0 missing values", "Pass"],
      ["TC04", "Humidity in valid range", "relative_humidity_2m", "All values within 0-100%", "Pass"],
      ["TC05", "No target leakage", "Model feature list; rain_prev1h", "precipitation not a feature; rain_prev1h equals previous hour's rain", "Pass"],
      ["TC06", "All classes present", "intensity column", "Classes 0, 1, 2, 3 exist", "Pass"],
      ["TC07", "Valid probability output", "100 rows", "Shape (100, 4); each row sums to 1", "Pass"],
      ["TC08", "Reported accuracy reproducible", "Re-created test split", f"Accuracy = {pct(acc)} and > baseline", "Pass"],
      ["TC09", "Typical dry conditions", "Median feature values", "Predicted class = No Rain", "Pass"],
      ["TC10", "Stormy conditions", "RH 97%, full cloud, 8 mm rain in previous hour", "Moderate or Heavy", "Pass"],
      ["TC11", "Web application end to end", "app.py (headless)", "Runs without exception; shows result", "Pass"],
      ["TC12", "Live features match training features", "Last 500 raw hours through live.build_features",
       "Time and rain-history features equal to training; no missing model features", "Pass"],
      ["TC13", "Web application in live mode", "app.py with a simulated Open-Meteo response",
       "Runs without exception; shows result and next-hours table", "Pass"]],
     [0.6, 1.6, 1.8, 2.3, 0.7]))
add(("h2", "7.3 Test Results"))
add(("p", "All 13 automated test cases passed (pytest output: \"13 passed\"). In particular, TC05 confirms that the "
     "model never sees the rain of the hour it predicts, and TC08 confirms that the accuracy reported in this "
     "document is exactly reproducible from the saved model. TC12 and TC13 use stored data in place of the "
     "live API, so the tests also run without an internet connection."))

# ======================= CHAPTER 8
add(("h1", "RESULTS AND DISCUSSION"))
add(("h2", "8.1 Exploratory Data Analysis"))
add(("p", "Figure 8.1 shows the class distribution on a logarithmic scale. The data is highly imbalanced: "
     f"{base * 100:.1f}% of hours are dry, 15.3% have light rain, 1.1% moderate and only 0.16% heavy rain. "
     "Accuracy alone can therefore be misleading, and macro-averaged F1 is also reported."))
add(("figure", "01_class_distribution.png", "Figure 8.1: Distribution of rainfall intensity classes", 4.2))
add(("p", "Figure 8.2 shows the Pearson correlation of every feature with the rain rate. Recent rainfall, low "
     "and mid cloud cover, dew point and humidity are positively correlated. The strongest negative correlations "
     "are with the one-hour temperature change (rain cools the air), dew-point depression and vapour-pressure "
     "deficit (dry-air indicators). All single-feature correlations are modest (below 0.5), which is why a "
     "non-linear model that combines many features is needed."))
add(("figure", "02_correlation_with_rainfall.png", "Figure 8.2: Correlation of features with rainfall rate", 4.6))
add(("figure", "03_correlation_heatmap.png", "Figure 8.3: Correlation heatmap of the most correlated features", 5.6))
add(("h2", "8.2 Feature Ranking"))
top = RANK.head(10)
add(("table", "Table 8.1: Top 10 features by average rank of four methods",
     ["Rank", "Feature", "|Correlation|", "Mutual info", "RF importance", "XGB importance"],
     [[str(i + 1), f, f"{r['corr']:.3f}", f"{r['mutual_info']:.3f}", f"{r['rf']:.3f}", f"{r['xgb']:.3f}"]
      for i, (f, r) in enumerate(top.iterrows())], [0.6, 2.2, 1.1, 1.1, 1.1, 1.1]))
add(("figure", "04_xgb_feature_importance.png", "Figure 8.4: XGBoost feature importance (gain)", 4.6))
add(("h2", "8.3 Model Comparison"))
add(("table", "Table 8.2: Performance of all models on the test set (14,021 hours)",
     ["Model", "Features", "Accuracy", "Precision (w)", "Recall (w)", "F1 (w)", "F1 (macro)"],
     [[r["model"], "All (38)" if r["features"] == "All" else "Selected (20)", pct(r["accuracy"]),
       f"{r['precision_w']:.3f}", f"{r['recall_w']:.3f}", f"{r['f1_w']:.3f}", f"{r['f1_macro']:.3f}"] for r in comp],
     [1.4, 1.2, 0.95, 1.0, 0.9, 0.8, 0.9]))
add(("figure", "05_model_comparison.png", "Figure 8.5: Accuracy of the models with all and selected features", 6.0))
add(("p", f"XGBoost achieved the best accuracy ({pct(acc)}), weighted F1 ({row('XGBoost','All')['f1_w']:.3f}) and "
     f"macro F1 ({row('XGBoost','All')['f1_macro']:.3f}), followed by Random Forest "
     f"({pct(row('Random Forest','All')['accuracy'])}), SVM ({pct(row('SVM','All')['accuracy'])}) and Decision "
     f"Tree ({pct(row('Decision Tree','All')['accuracy'])}). Boosting reduces bias by concentrating on the "
     "hard (rainy) examples, while its regularisation prevents the overfitting seen in the single decision "
     "tree. As in the base paper, removing features considered less important slightly reduced accuracy for "
     "every model, showing that the weaker features still carry complementary information. The final model "
     "therefore uses all 38 features."))
add(("h2", "8.4 Detailed Evaluation of XGBoost"))
add(("table", "Table 8.3: Per-class performance of XGBoost", ["Class", "Precision", "Recall", "F1-score", "Support"],
     [[c, f"{rep[c]['precision']:.3f}", f"{rep[c]['recall']:.3f}", f"{rep[c]['f1-score']:.3f}",
       f"{int(rep[c]['support']):,}"] for c in ["No Rain", "Light", "Moderate", "Heavy"]],
     [1.6, 1.3, 1.3, 1.3, 1.3]))
add(("figure", "06_xgb_confusion_matrix.png", "Figure 8.6: Confusion matrix of XGBoost on the test set", 4.4))
add(("p", f"5-fold stratified cross-validation on the training data gave a mean accuracy of {pct(cv)} with a "
     f"standard deviation of {META['cv_accuracy_std'] * 100:.2f}%, which shows that the result is stable and "
     "not due to a favourable split. The confusion matrix shows that No Rain and Light hours are classified "
     "well. Most errors lie between No Rain and Light, around the 0.1 mm/h boundary where trace rain is hard "
     "to distinguish. Moderate and Heavy hours are usually recognised as rainy but are often under-estimated "
     "by one class: of the 23 heavy hours in the test set, 17 were predicted as Moderate. This is expected given "
     "that only 113 heavy hours occur in eight years."))
add(("h2", "8.5 Explainability with SHAP"))
add(("p", "Figure 8.7 shows the SHAP summary for the Heavy class. Each dot is one hour; its position shows how "
     "much the feature pushed the prediction towards (right) or away from (left) heavy rain, and its colour "
     "shows the feature value. Heavy rain in the previous hour is the strongest driver. A sudden drop in "
     "temperature over the last hour (the cooling caused by a convective downpour), thick low and high cloud, "
     "strong and rising wind gusts, lower sea-level pressure and a small dew-point depression (nearly saturated "
     "air) all push the prediction towards heavy rain. These relationships agree with meteorological "
     "understanding of convective storms, which increases confidence in the model."))
add(("figure", "07_shap_heavy_rain.png", "Figure 8.7: SHAP summary plot for the Heavy class", 5.0))
add(("h2", "8.6 Comparison with the Base Paper"))
add(("table", "Table 8.4: Comparison with the base paper", ["Aspect", "Base paper (Pathan et al., 2025)", "This project"],
     [["Task", "Binary (rain / no rain)", "4-class rainfall intensity"],
      ["Data", "NOAA daily, 3 stations, 5 years", "ERA5 hourly, Tirupati, 8 years (70,104 h)"],
      ["Features", "3 - 11", "38 (incl. humidity, pressure, cloud)"],
      ["Feature analysis", "Correlation, LASSO", "Correlation, mutual information, RF, XGBoost"],
      ["Best accuracy", "67 - 83%", pct(acc)],
      ["Explainability", "Feature importance", "Feature importance + SHAP"],
      ["Application", "None", "Streamlit web app"]], [1.6, 2.7, 2.7]))
add(("p", "The datasets differ, so the numbers are not directly comparable. Nevertheless, the proposed system "
     "achieves higher accuracy on a harder four-class task while also providing explanations and a usable "
     "interface."))
add(("h2", "8.7 Discussion on the Target Accuracy"))
add(("p", "A target of 96% accuracy was initially set. Several honest formulations were evaluated with 5-fold "
     "cross-validation (Table 8.5)."))
add(("table", "Table 8.5: Accuracy of the formulations explored", ["Formulation", "Accuracy (5-fold CV)"],
     [["Daily rainfall, IMD intensity classes (Tirupati)", "86.6%"],
      ["Daily + sunshine, evapotranspiration, wet-bulb temperature, cloud range", "86.9%"],
      ["Hourly intensity, current weather and tendencies only", "91.3%"],
      ["Hourly intensity with rainfall history (final system)", "92.2% (test: 92.8%)"]], [5.0, 2.0]))
add(("p", "Accuracy levels off at about 92-93%. The remaining errors lie on the inherently fuzzy boundary between "
     "trace and light rain and in the very rare Heavy class. Higher figures could only be obtained through data "
     "leakage: using same-day quantities that already contain the answer (such as hours of precipitation), "
     "oversampling or scaling before the train/test split, or reporting training accuracy. These were "
     "deliberately avoided, and test case TC05 verifies the absence of leakage."))
add(("h2", "8.8 Web Application"))
add(("p", "The Streamlit application is started with the command streamlit run app.py and opens in the browser. "
     "The sidebar contains the month and hour and sliders for the weather parameters. The main panel shows the "
     "predicted intensity class with an icon, the model's confidence, a bar chart of the probability of each "
     "class, practical advice (for example, \"Moderate rain: skip irrigation; expect slow traffic\") and an "
     "expandable section with the evaluation figures. For typical dry conditions the application predicts "
     "No Rain with about 99% confidence; for humid, fully clouded conditions with recent rain it predicts "
     "Moderate rain."))
add(("h3", "8.8.1 Live Mode"))
add(("p", "Selecting Live (Open-Meteo) in the sidebar removes the need to enter any values. The application "
     "downloads the current weather for Tirupati, predicts the intensity class for the current hour, and shows "
     "a table with the predicted class, confidence and chance of rain (one minus the No Rain probability) for "
     "the next six hours. An expandable section lists the live values the model received and, for comparison, "
     "Open-Meteo's own rain estimate for the hour. For example, on 17 December 2026 at 18:00 IST the live data "
     "showed 66% relative humidity, 26.1 °C and no rain in the previous 24 hours, and the application correctly "
     "predicted No Rain for the current hour and the following six. Because the next-hour outlook uses "
     "forecast weather as input, it is less certain than the current-hour prediction, and the application "
     "states this."))

# ======================= CHAPTER 9
add(("h1", "CONCLUSION AND FUTURE ENHANCEMENTS"))
add(("h2", "9.1 Conclusion"))
add(("p", "This project developed a complete machine-learning system for predicting hourly rainfall intensity at "
     "Tirupati from meteorological parameters. Eight years of hourly ERA5 data were collected, cleaned and "
     "enriched with 38 features. Four feature-ranking methods identified recent rainfall, low and mid cloud "
     "cover, humidity, dew point and short-term temperature change as the most important parameters. Among four "
     f"classifiers, XGBoost performed best with {pct(acc)} test accuracy and {pct(cv)} cross-validated accuracy, "
     f"well above the {pct(base)} majority baseline. The pipeline is free of data leakage, fully reproducible "
     "and verified by 13 automated tests. SHAP explanations make the model's decisions transparent, and the "
     "Streamlit application, with its free live mode based on the Open-Meteo Forecast API, makes the model "
     "usable by non-experts without entering any values. The main limitation is the low recall for "
     "the rare Heavy class."))
add(("h2", "9.2 Future Enhancements"))
add(("numbered", [
    "Handle class imbalance with class weights, or SMOTE applied to the training data only, to improve "
    "recall for heavy rain.",
    "Tune hyper-parameters systematically with RandomizedSearchCV or Optuna.",
    "Add neighbouring stations (Chittoor, Chennai, Nellore) to obtain more heavy-rain examples and a more "
    "general model.",
    "Validate with a time-based split (train 2018-2023, test 2024-2025).",
    "Validate the live-mode outlook for the next hours against observed rainfall over a full monsoon season.",
    "Compare with deep-learning sequence models such as LSTM and 1D-CNN.",
    "Deploy the application on the cloud and add SMS or WhatsApp alerts for heavy rain.",
]))

# ======================= REFERENCES
REFERENCES = [
    "M. S. Pathan, P. Nadella, Y. U. Haq, S. Chaudhury, J. Wu, A. Nag and S. Dev, \"A Systematic Analysis of "
    "Meteorological Parameters in Predicting Rainfall Events,\" IEEE Access, vol. 13, pp. 111529-111541, 2025.",
    "S. Manandhar, S. Dev, Y. H. Lee, Y. S. Meng and S. Winkler, \"A data-driven approach for accurate rainfall "
    "prediction,\" IEEE Trans. Geosci. Remote Sens., vol. 57, no. 11, pp. 9323-9331, 2019.",
    "R. E. N. Macabiog and J. C. Dela Cruz, \"Rainfall predictive approach for La Trinidad, Benguet using machine "
    "learning classification,\" in Proc. IEEE HNICEM, 2019, pp. 1-6.",
    "I. Gad and D. Hosahalli, \"A comparative study of prediction and classification models on NCDC weather "
    "data,\" Int. J. Comput. Appl., vol. 44, no. 5, pp. 414-425, 2022.",
    "A. M. Bagirov and A. Mahmood, \"A comparative assessment of models to predict monthly rainfall in "
    "Australia,\" Water Resour. Manage., vol. 32, no. 5, pp. 1777-1794, 2018.",
    "M.-H. Yen, D.-W. Liu, Y.-C. Hsin, C.-E. Lin and C.-C. Chen, \"Application of the deep learning for the "
    "prediction of rainfall in southern Taiwan,\" Sci. Rep., vol. 9, pp. 1-9, 2019.",
    "T. Chen and C. Guestrin, \"XGBoost: A scalable tree boosting system,\" in Proc. 22nd ACM SIGKDD Int. Conf. "
    "Knowledge Discovery and Data Mining, 2016, pp. 785-794.",
    "S. M. Lundberg and S.-I. Lee, \"A unified approach to interpreting model predictions,\" in Proc. NeurIPS, "
    "2017, pp. 4765-4774.",
    "H. Hersbach et al., \"The ERA5 global reanalysis,\" Q. J. R. Meteorol. Soc., vol. 146, no. 730, "
    "pp. 1999-2049, 2020.",
    "L. Breiman, \"Random forests,\" Machine Learning, vol. 45, no. 1, pp. 5-32, 2001.",
    "C. Cortes and V. Vapnik, \"Support-vector networks,\" Machine Learning, vol. 20, no. 3, pp. 273-297, 1995.",
    "F. Pedregosa et al., \"Scikit-learn: Machine learning in Python,\" J. Mach. Learn. Res., vol. 12, "
    "pp. 2825-2830, 2011.",
    "American Meteorological Society, \"Rain,\" Glossary of Meteorology. [Online]. Available: "
    "https://glossary.ametsoc.org/wiki/Rain",
    "P. Zippenfenig, Open-Meteo.com Weather API, 2023. [Online]. Available: https://open-meteo.com",
]

APPENDIX = [("A.1 fetch_data.py", ROOT / "src" / "fetch_data.py"),
            ("A.2 preprocess.py", ROOT / "src" / "preprocess.py"),
            ("A.3 train.py", ROOT / "src" / "train.py"),
            ("A.4 live.py", ROOT / "src" / "live.py"),
            ("A.5 app.py", ROOT / "app.py"),
            ("A.6 tests/test_pipeline.py", ROOT / "tests" / "test_pipeline.py")]
