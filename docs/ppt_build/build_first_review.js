// First-review deck following the department agenda.
// Run: node build_first_review.js   (needs outputs/metrics.json, models/meta.json, outputs/*.png)
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..", "..");
const OUT = path.join(ROOT, "outputs");
const metrics = JSON.parse(fs.readFileSync(path.join(OUT, "metrics.json"), "utf8"));
const meta = JSON.parse(fs.readFileSync(path.join(ROOT, "models", "meta.json"), "utf8"));
const pct = (v) => (v * 100).toFixed(2) + "%";
const img = (f) => path.join(OUT, f);
function pngSize(f) { const b = fs.readFileSync(img(f)); return [b.readUInt32BE(16), b.readUInt32BE(20)]; }
// place an image inside a box, keeping its aspect ratio, centred
function fit(s, f, x, y, w, h) {
  const [pw, ph] = pngSize(f); const r = Math.min(w / pw, h / ph);
  const iw = pw * r, ih = ph * r;
  s.addImage({ path: img(f), x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih });
}

const C = { ink: "16283A", teal: "1F7A8C", sky: "BFDBF7", mist: "EEF4F8", amber: "F2A541",
            white: "FFFFFF", grey: "5A6B7B", tealLight: "E3F1F3", amberLight: "FBE7C6" };
const HEAD = "Cambria", BODY = "Calibri";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.title = "Rainfall Intensity Prediction using XGBoost - First Review";
pres.author = "Batch 11, Dept. of CSE, SVCE Tirupati";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.white },
  objects: [
    { text: { text: "Batch 11  |  Dept. of CSE, SVCE Tirupati  |  First Review",
              options: { x: 0.6, y: 7.0, w: 8, h: 0.35, fontSize: 10, color: C.grey, fontFace: BODY } } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9,
                                fontFace: HEAD, fontSize: 32, bold: true, color: C.ink, valign: "middle" }, text: "" } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.35, fontSize: 10, color: C.grey, fontFace: BODY },
});
pres.defineSlideMaster({ title: "DARK", background: { color: C.ink }, objects: [] });

const T = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, fontFace: BODY, fontSize: 16,
  color: C.ink, valign: "top", margin: 0.05 }, o));
const bullets = (items, o = {}) => items.map((t, i) => ({
  text: t, options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 8, ...o } }));
const card = (s, x, y, w, h, fill = C.mist) => s.addShape(pres.shapes.ROUNDED_RECTANGLE,
  { x, y, w, h, fill: { color: fill }, line: { color: fill }, rectRadius: 0.12 });
const circle = (s, x, y, d, label, fill = C.teal, fc = C.white) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill } });
  T(s, label, { x, y, w: d, h: d, align: "center", valign: "middle", bold: true, color: fc,
                fontSize: d > 0.6 ? 18 : 14, margin: 0 });
};
const content = (title, notes) => {
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
};
const tableOpts = (o) => Object.assign({ fontFace: BODY, color: C.ink, valign: "middle",
  border: { type: "solid", pt: 0.5, color: "C9D6E0" }, fill: { color: C.white } }, o);
const hdrRow = (cols, fill = C.teal) => cols.map((t) => ({ text: t, options: { bold: true, color: C.white, fill: { color: fill } } }));

// ============================================================ 1  Title
{
  const s = pres.addSlide({ masterName: "DARK" });
  T(s, "SRI VENKATESWARA COLLEGE OF ENGINEERING, TIRUPATI (AUTONOMOUS)", { x: 0.7, y: 0.45, w: 12, h: 0.45,
    fontSize: 14, color: C.sky, bold: true });
  T(s, "Department of Computer Science and Engineering  |  Academic Year 2026-27  |  Batch No. 11",
    { x: 0.7, y: 0.9, w: 12, h: 0.45, fontSize: 13, color: C.sky });
  T(s, "Machine Learning-Based Rainfall Intensity Prediction using Meteorological Parameters",
    { x: 0.7, y: 1.65, w: 11.6, h: 1.75, fontFace: HEAD, fontSize: 38, bold: true, color: C.white });
  T(s, "First Review: an XGBoost approach compared with Decision Tree, SVM and Random Forest",
    { x: 0.7, y: 3.45, w: 11.6, h: 0.85, fontSize: 18, italic: true, color: C.amber });
  const team = [["23BFA05418", "S. Meghana"], ["24BFA05L36", "J. Janaki"],
                ["23BFA05448", "V. Yagna Sri"], ["23BFA05438", "T. Jyothsna Priya"]];
  team.forEach(([r, n], i) => {
    const x = 0.7 + i * 3.0;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 4.5, w: 2.8, h: 1.0, fill: { color: "22394F" },
      line: { color: "22394F" }, rectRadius: 0.1 });
    T(s, [{ text: n, options: { bold: true, color: C.white, fontSize: 16, breakLine: true } },
          { text: r, options: { color: C.sky, fontSize: 13 } }], { x: x + 0.15, y: 4.6, w: 2.5, h: 0.8 });
  });
  T(s, "Project Guide: ______________________          Project Coordinator: ______________________",
    { x: 0.7, y: 6.2, w: 12, h: 0.45, fontSize: 15, color: C.white });
  s.addNotes("Introduce the team, guide and title. One line: we predict HOW HEAVILY it rains, not just whether it rains.");
}

// ============================================================ 2  Agenda
{
  const s = content("Agenda");
  const items = ["Abstract", "Introduction", "Literature Review", "Existing System and Drawbacks",
    "Proposed System and Perspectives", "Module Description", "Architecture and Requirements", "UML Diagrams",
    "Implementation and Experimental Results", "Future Enhancements", "Conclusions and References"];
  items.forEach((t, i) => {
    const col = i < 6 ? 0 : 1, row = col ? i - 6 : i;
    const x = 0.9 + col * 6.1, y = 1.6 + row * 0.82;
    circle(s, x, y, 0.55, String(i + 1), col ? C.amber : C.teal, col ? C.ink : C.white);
    T(s, t, { x: x + 0.75, y: y + 0.03, w: 5.35, h: 0.5, fontSize: 18, valign: "middle" });
  });
}

// ============================================================ 3  Abstract
{
  const s = content("Abstract", "Summarise; don't read the paragraph word for word.");
  card(s, 0.6, 1.45, 8.2, 5.3);
  T(s, "Rainfall information is vital for agriculture, irrigation planning, flood warning and water-resource " +
    "management, yet most ML studies only predict whether it will rain. This project predicts rainfall " +
    "INTENSITY, the rain rate in mm per hour, in four classes: No Rain, Light, Moderate and Heavy. " +
    "Eight years (2018-2025) of hourly meteorological data for Tirupati (temperature, humidity, dew point, " +
    "pressure, cloud cover, wind, solar radiation and vapour-pressure deficit) are pre-processed and " +
    "enriched with tendency and persistence features. Feature selection ranks the most informative parameters. " +
    "An XGBoost classifier is trained and compared with Decision Tree, SVM and Random Forest using accuracy, " +
    "precision, recall and F1-score. SHAP explains the predictions, and a Streamlit web app makes them usable " +
    "by farmers and planners.",
    { x: 0.9, y: 1.65, w: 7.6, h: 4.95, fontSize: 17, lineSpacingMultiple: 1.1 });
  const kpi = [[pct(meta.test_accuracy), "XGBoost test accuracy"], [meta.n_hours.toLocaleString("en-IN"), "hours of weather data"],
               ["4", "intensity classes"]];
  kpi.forEach(([v, l], i) => {
    const y = 1.45 + i * 1.8;
    card(s, 9.2, y, 3.5, 1.6, i === 0 ? C.ink : C.tealLight);
    T(s, v, { x: 9.4, y: y + 0.12, w: 3.1, h: 0.85, fontSize: 36, bold: true, fontFace: HEAD, color: i === 0 ? C.amber : C.teal });
    T(s, l, { x: 9.4, y: y + 1.0, w: 3.1, h: 0.45, fontSize: 15, color: i === 0 ? C.white : C.grey });
  });
}

// ============================================================ 4  Introduction
{
  const s = content("Introduction");
  T(s, bullets([
    "Rainfall drives Indian agriculture: about half of the net sown area is rain-fed",
    "Tirupati and coastal Andhra Pradesh get rain from both the south-west and north-east monsoons, plus cyclones",
    "How much it rains matters as much as whether it rains: light rain helps crops, while heavy rain causes waterlogging and floods",
    "Rainfall depends on many interacting parameters: humidity, pressure, cloud, wind, temperature",
    "Machine learning can learn these non-linear relationships from historical data",
  ]), { x: 0.6, y: 1.5, w: 7.2, h: 5.2, fontSize: 18 });
  const uses = [["Agriculture", "sowing, spraying, irrigation"], ["Water resources", "reservoir & tank planning"],
                ["Disaster management", "flood early warning"], ["Transport & events", "road and outdoor planning"]];
  uses.forEach(([h, d], i) => {
    const y = 1.5 + i * 1.3;
    card(s, 8.3, y, 4.4, 1.1);
    circle(s, 8.5, y + 0.2, 0.7, String(i + 1), i % 2 ? C.amber : C.teal, i % 2 ? C.ink : C.white);
    T(s, [{ text: h, options: { bold: true, fontSize: 17, breakLine: true } },
          { text: d, options: { fontSize: 14, color: C.grey } }], { x: 9.35, y: y + 0.15, w: 3.2, h: 0.85 });
  });
}

// ============================================================ 5  Literature review
{
  const s = content("Literature Review");
  const rows = [
    ["1", "Pathan et al., IEEE Access 2025 (base paper)", "Correlation + LASSO; CART, SVM, KNN, DNN, LSTM, 1D-CNN", "NOAA: US, Canada, Ireland; 5 yrs", "Wind most important; binary only; 67-83% accuracy"],
    ["2", "Manandhar et al., IEEE TGRS 2019", "Feature analysis + ML classifier", "Singapore station; 4 yrs", "PWV and solar radiation key; 79.6% accuracy"],
    ["3", "Macabiog & Dela Cruz, HNICEM 2019", "LDA, CART, SVM, ANN, KNN", "La Trinidad, Philippines", "KNN best (81%); temperature, cloud, pressure useful"],
    ["4", "Gad & Hosahalli, IJCA 2022", "LR, SVM, CART, KNN, RF, XGBoost, ANN", "NCDC weather data", "Tree ensembles and XGBoost among the best"],
    ["5", "Bagirov & Mahmood, Water Resour. Manage. 2018", "SVR, MLR, KNN, ANN", "24 Australian stations, 1970-2014", "SVM and ANN capture non-linearity best"],
    ["6", "Yen et al., Scientific Reports 2019", "Echo State Network / DeepESN", "Southern Taiwan", "Pressure and humidity most influential"],
  ];
  s.addTable([hdrRow(["#", "Authors / Year", "Method", "Data", "Finding / Gap"]), ...rows],
    tableOpts({ x: 0.6, y: 1.4, w: 12.1, colW: [0.4, 2.8, 3.2, 2.5, 3.2], fontSize: 12, rowH: 0.72 }));
  T(s, "Gap: none of these predicts rainfall INTENSITY classes with an explainable model and a usable interface.",
    { x: 0.6, y: 6.5, w: 12.1, h: 0.4, fontSize: 15, italic: true, color: C.teal, bold: true });
}

// ============================================================ 6  Existing system & drawbacks
{
  const s = content("Existing System and Drawbacks");
  card(s, 0.6, 1.45, 5.6, 5.3);
  T(s, "Existing system (base paper)", { x: 0.9, y: 1.6, w: 5.0, h: 0.5, fontSize: 21, bold: true, color: C.grey, fontFace: HEAD });
  T(s, bullets([
    "NOAA daily data from 3 stations (US, Canada, Ireland), 2015-2020",
    "Target: PRCP over 0.1 inch/day, i.e. rain or no rain",
    "Feature analysis with Pearson correlation and LASSO",
    "Models: CART, SVM, KNN, DNN, LSTM, 1D-ConvNet",
    "80/20 split; accuracy, weighted precision, recall, F1",
  ]), { x: 0.9, y: 2.2, w: 5.1, h: 4.4, fontSize: 16 });
  const drawbacks = [
    ["Binary output only", "Says if it rains, not how heavily"],
    ["Few, weak features", "No humidity, pressure or cloud cover; at most 11 features"],
    ["Modest performance", "Accuracy 67-83%; precision and recall about 0.5-0.6"],
    ["Small data", "Daily data over 5 years; Canada lost 35% of rows to nulls"],
    ["No explainability or tool", "No per-prediction explanation; no app for end users"],
  ];
  drawbacks.forEach(([h, d], i) => {
    const y = 1.45 + i * 1.07;
    card(s, 6.5, y, 6.2, 0.95, C.amberLight);
    circle(s, 6.65, y + 0.2, 0.55, "!", C.amber, C.ink);
    T(s, [{ text: h + ": ", options: { bold: true } }, { text: d }], { x: 7.35, y: y + 0.1, w: 5.2, h: 0.75, fontSize: 15, valign: "middle" });
  });
}

// ============================================================ 7  Proposed system & perspectives
{
  const s = content("Proposed System and Perspectives");
  card(s, 0.6, 1.45, 6.0, 5.3, C.tealLight);
  T(s, "Proposed system", { x: 0.9, y: 1.6, w: 5.4, h: 0.5, fontSize: 21, bold: true, color: C.teal, fontFace: HEAD });
  T(s, bullets([
    "4-class rainfall intensity: rain rate in mm/h",
    "8 years of hourly ERA5 data for Tirupati; 38 features",
    "Adds humidity, dew point, pressure, cloud layers, radiation",
    "Tendency (1h/3h change) and rain-history features",
    "Feature ranking by 4 methods (correlation, MI, RF, XGBoost)",
    "XGBoost vs Decision Tree, SVM, Random Forest",
    "SHAP explanations + Streamlit web app",
  ]), { x: 0.9, y: 2.2, w: 5.5, h: 4.4, fontSize: 16 });
  T(s, "Perspectives", { x: 6.95, y: 1.45, w: 5.7, h: 0.5, fontSize: 21, bold: true, color: C.ink, fontFace: HEAD });
  const pers = [["Farmer", "Plan spraying, irrigation, harvest"],
                ["Disaster cell", "Early flag for heavy-rain hours"],
                ["Water board", "Anticipate inflow to tanks and reservoirs"],
                ["Researcher", "Which parameters drive intensity (SHAP)"]];
  pers.forEach(([h, d], i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 6.95 + col * 2.9, y = 2.05 + row * 2.35;
    card(s, x, y, 2.75, 2.15);
    circle(s, x + 0.2, y + 0.2, 0.6, String(i + 1), col ? C.amber : C.teal, col ? C.ink : C.white);
    T(s, h, { x: x + 0.2, y: y + 0.9, w: 2.4, h: 0.4, bold: true, fontSize: 16 });
    T(s, d, { x: x + 0.2, y: y + 1.3, w: 2.4, h: 0.8, fontSize: 14, color: C.grey });
  });
}

// ============================================================ 8  Module description
{
  const s = content("Module Description");
  const mods = [
    ["Data Collection", "8 years of hourly Tirupati weather from the Open-Meteo API (ERA5)"],
    ["Pre-processing", "Remove duplicates, interpolate gaps, clip outliers"],
    ["Feature Engineering", "Cyclic time, tendencies, dew-point depression, rain history"],
    ["Target Creation", "Rain rate (mm/h) to No Rain / Light / Moderate / Heavy"],
    ["Feature Selection", "Average rank of correlation, MI, RF and XGBoost importance"],
    ["Model Training", "XGBoost + Decision Tree, SVM, Random Forest (80/20 split)"],
    ["Evaluation & XAI", "Accuracy, precision, recall, F1, confusion matrix, SHAP"],
    ["Web Application", "Streamlit UI: weather in, intensity class and advice out"],
  ];
  mods.forEach(([h, d], i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 0.6 + col * 6.15, y = 1.45 + row * 1.33;
    card(s, x, y, 5.95, 1.18);
    circle(s, x + 0.2, y + 0.27, 0.64, String(i + 1));
    T(s, [{ text: h, options: { bold: true, fontSize: 17, breakLine: true } },
          { text: d, options: { fontSize: 14, color: C.grey } }], { x: x + 1.05, y: y + 0.08, w: 4.75, h: 1.05 });
  });
}

// ============================================================ 9  Architecture
{
  const s = content("System Architecture", "Walk the pipeline left to right, then the detail cards.");
  const steps = ["Weather data\n(Open-Meteo / ERA5)", "Pre-processing", "Feature\nengineering",
                 "Feature\nselection", "XGBoost\ntraining", "Evaluation\n& SHAP", "Streamlit\nprediction app"];
  const w = 1.55, gap = 0.2, y = 1.9;
  steps.forEach((t, i) => {
    const x = 0.6 + i * (w + gap);
    const hl = i === 4;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 1.4, rectRadius: 0.1,
      fill: { color: hl ? C.amber : C.teal }, line: { color: hl ? C.amber : C.teal } });
    T(s, t, { x, y, w, h: 1.4, align: "center", valign: "middle", fontSize: 14, bold: true,
              color: hl ? C.ink : C.white, margin: 0.05 });
    if (i < steps.length - 1)
      s.addShape(pres.shapes.RIGHT_ARROW, { x: x + w + 0.02, y: y + 0.58, w: gap - 0.04, h: 0.25,
        fill: { color: C.grey }, line: { color: C.grey } });
  });
  const details = [
    ["Input layer", "14 hourly ERA5 variables: temperature, humidity, pressure, cloud, wind, radiation, rain"],
    ["Processing layer", "Interpolation, outlier clipping, 38 engineered features, AMS intensity classes"],
    ["Model layer", "XGBoost (800 trees, depth 7, lr 0.05) + DT, SVM, RF baselines; 80/20 stratified split, 5-fold CV"],
    ["Presentation layer", "Streamlit app: sliders in; class, probabilities and advice out"],
  ];
  details.forEach(([h, d], i) => {
    const x = 0.6 + (i % 2) * 6.15, yy = 3.75 + Math.floor(i / 2) * 1.5;
    card(s, x, yy, 5.95, 1.3);
    T(s, [{ text: h, options: { bold: true, color: C.teal, breakLine: true } }, { text: d, options: { fontSize: 14 } }],
      { x: x + 0.2, y: yy + 0.1, w: 5.6, h: 1.1, fontSize: 16, valign: "middle" });
  });
}

// ============================================================ 10 Requirements
{
  const s = content("Hardware and Software Requirements");
  const blocks = [
    ["Hardware", ["Processor: Intel Core i5 / AMD Ryzen 5 or above", "RAM: 8 GB minimum (16 GB recommended)",
                  "Storage: 5 GB free", "Internet connection for data download"]],
    ["Software", ["OS: Windows 10/11 or Linux", "Python 3.10+ (Anaconda)",
                  "pandas, numpy, scikit-learn, xgboost, shap", "matplotlib, seaborn, streamlit",
                  "VS Code / Jupyter Notebook; web browser"]],
  ];
  blocks.forEach(([h, items], i) => {
    const x = 0.6 + i * 6.2;
    card(s, x, 1.45, 5.9, 5.3, i ? C.tealLight : C.mist);
    circle(s, x + 0.3, 1.65, 0.7, i ? "SW" : "HW", i ? C.teal : C.ink);
    T(s, h, { x: x + 1.2, y: 1.75, w: 4.4, h: 0.55, fontSize: 22, bold: true, color: C.ink, fontFace: HEAD });
    T(s, bullets(items), { x: x + 0.3, y: 2.65, w: 5.3, h: 3.9, fontSize: 18 });
  });
}

// ============================================================ 11-14  UML
const uml = [
  ["UML Diagrams: Use Case Diagram", "uml_use_case.png",
   "Two actors. The user enters weather values and gets predictions; the admin collects data and trains the models."],
  ["UML Diagrams: Class Diagram", "uml_class.png",
   "One class per module. The data flows Fetcher, Preprocessor, FeatureSelector, ModelTrainer; the app uses the trained XGBoost model."],
  ["UML Diagrams: Sequence Diagram", "uml_sequence.png",
   "What happens when the user presses predict in the app."],
  ["UML Diagrams: Activity Diagram", "uml_activity.png",
   "End-to-end workflow, including the tuning loop until the best model is chosen."],
];
uml.forEach(([t, f, n]) => {
  const s = content(t, n);
  fit(s, f, 0.6, 1.35, 12.1, 5.5);
});

// ============================================================ 15 Implementation
{
  const s = content("Implementation");
  const steps = [
    ["fetch_data.py", "Calls the Open-Meteo archive API for 2018-2025, 14 hourly variables, saved to CSV"],
    ["preprocess.py", "Interpolation, clipping, 38 features, AMS intensity classes"],
    ["train.py", "Feature ranking; trains 4 models on all and selected features; metrics, plots, SHAP; saves the model"],
    ["app.py", "Streamlit UI that loads xgb_model.json and predicts from slider inputs"],
  ];
  steps.forEach(([f, d], i) => {
    const y = 1.45 + i * 1.28;
    card(s, 0.6, y, 6.3, 1.12);
    T(s, [{ text: f, options: { bold: true, color: C.teal, fontSize: 17, fontFace: "Courier New", breakLine: true } },
          { text: d, options: { fontSize: 14 } }], { x: 0.85, y: y + 0.08, w: 5.9, h: 0.98 });
  });
  card(s, 7.2, 1.45, 5.5, 5.0, C.ink);
  T(s, "train.py (core)", { x: 7.45, y: 1.55, w: 5.0, h: 0.4, fontSize: 14, bold: true, color: C.amber });
  T(s, [
    "X_tr, X_te, y_tr, y_te = train_test_split(",
    "    X, y, test_size=0.2, stratify=y)",
    "",
    "model = XGBClassifier(",
    "    n_estimators=800, max_depth=7,",
    "    learning_rate=0.05, subsample=0.9,",
    "    colsample_bytree=0.8,",
    "    objective=\"multi:softprob\")",
    "model.fit(X_tr, y_tr)",
    "",
    "pred = model.predict(X_te)",
    "accuracy_score(y_te, pred)  # 0.9278",
  ].join("\n"), { x: 7.45, y: 2.0, w: 5.1, h: 4.3, fontSize: 13, fontFace: "Courier New", color: C.white });
  T(s, "Run: streamlit run app.py", { x: 7.2, y: 6.5, w: 5.5, h: 0.35, fontSize: 13, italic: true, color: C.grey });
}

// ============================================================ 16 Results: accuracy
{
  const s = content("Experimental Results: Model Accuracy");
  const comp = metrics.comparison;
  const best = (m) => comp.filter((r) => r.model === m && r.features === "All")[0];
  const order = ["Decision Tree", "SVM", "Random Forest", "XGBoost"];
  const accs = order.map((m) => +(best(m).accuracy * 100).toFixed(2));
  s.addChart(pres.charts.BAR, [{ name: "Accuracy (%)", labels: order, values: accs }], {
    x: 0.6, y: 1.4, w: 6.8, h: 5.3, barDir: "col", showTitle: true, title: "Test accuracy, all features (%)",
    titleFontSize: 14, titleColor: C.ink, titleFontFace: "+mn-lt", chartColors: [C.teal],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 12, dataLabelFormatCode: "0.00",
    dataLabelColor: C.ink, dataLabelFontFace: "+mn-lt", valAxisMinVal: 80, valAxisMaxVal: 95,
    valAxisLabelColor: C.grey, catAxisLabelColor: C.ink, catAxisLabelFontSize: 13,
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    valGridLine: { color: "E1E8EE", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false,
  });
  const stats = [[pct(meta.test_accuracy), "XGBoost test accuracy (best)"],
                 [pct(meta.cv_accuracy_mean), "XGBoost 5-fold CV accuracy"],
                 [pct(meta.baseline_accuracy), "Baseline: always \"No Rain\""]];
  stats.forEach(([v, l], i) => {
    const y = 1.45 + i * 1.75;
    card(s, 7.8, y, 4.9, 1.55, i === 0 ? C.ink : C.mist);
    T(s, v, { x: 8.05, y: y + 0.1, w: 4.4, h: 0.85, fontSize: 40, bold: true, fontFace: HEAD, color: i === 0 ? C.amber : C.teal });
    T(s, l, { x: 8.05, y: y + 0.95, w: 4.4, h: 0.45, fontSize: 15, color: i === 0 ? C.white : C.grey });
  });
  s.addNotes("Held-out 20% test set = 14,021 hours. 83.5% of hours are dry, so the baseline already scores 83.5%; XGBoost removes 56% of its errors.");
}

// ============================================================ 17 Results: table
{
  const s = content("Experimental Results: All vs Selected Features");
  const rows = metrics.comparison.map((r) => {
    const isBest = r.model === "XGBoost" && r.features === "All";
    const o = isBest ? { bold: true, fill: { color: C.amberLight } } : {};
    return [r.model, r.features === "All" ? "All (38)" : "Selected (20)", pct(r.accuracy),
            r.precision_w.toFixed(3), r.recall_w.toFixed(3), r.f1_w.toFixed(3), r.f1_macro.toFixed(3)]
      .map((t) => ({ text: t, options: o }));
  });
  s.addTable([hdrRow(["Model", "Features", "Accuracy", "Precision (w)", "Recall (w)", "F1 (w)", "F1 (macro)"]), ...rows],
    tableOpts({ x: 0.6, y: 1.4, w: 12.1, colW: [2.3, 1.9, 1.6, 1.6, 1.5, 1.4, 1.8], fontSize: 14, rowH: 0.48, align: "center" }));
  T(s, "As in the base paper, removing \"less important\" features slightly lowered accuracy for every model, so the final XGBoost uses all 38 features.",
    { x: 0.6, y: 6.25, w: 12.1, h: 0.6, fontSize: 15, italic: true, color: C.teal });
}

// ============================================================ 18 Results: confusion + importance
{
  const s = content("Results: Confusion Matrix & Feature Importance");
  fit(s, "06_xgb_confusion_matrix.png", 0.6, 1.35, 6.0, 4.6);
  fit(s, "04_xgb_feature_importance.png", 7.0, 1.35, 5.7, 5.55);
  T(s, "No Rain and Light are classified well. Moderate and Heavy are rare (113 heavy hours in 8 years) and are often under-estimated by one class.",
    { x: 0.6, y: 6.05, w: 6.0, h: 0.85, fontSize: 14, color: C.ink });
}

// ============================================================ 19 Future enhancements
{
  const s = content("Future Enhancements");
  const fe = [
    ["Class imbalance", "Class weights / SMOTE on training data only to raise Heavy-rain recall"],
    ["Hyper-parameter tuning", "RandomizedSearchCV / Optuna for XGBoost"],
    ["More stations", "Chittoor, Chennai, Nellore for more heavy-rain examples"],
    ["Time-based validation", "Train 2018-2023, test 2024-2025"],
    ["Live forecasting", "Pull current weather from the Open-Meteo forecast API into the app"],
    ["Deep learning", "Compare with LSTM / 1D-CNN on hourly sequences"],
  ];
  fe.forEach(([h, d], i) => {
    const col = i % 3, row = Math.floor(i / 3);
    const x = 0.6 + col * 4.1, y = 1.5 + row * 2.65;
    card(s, x, y, 3.9, 2.4, row ? C.tealLight : C.mist);
    circle(s, x + 0.25, y + 0.25, 0.65, String(i + 1), row ? C.amber : C.teal, row ? C.ink : C.white);
    T(s, h, { x: x + 0.25, y: y + 1.0, w: 3.4, h: 0.45, bold: true, fontSize: 18 });
    T(s, d, { x: x + 0.25, y: y + 1.45, w: 3.4, h: 0.85, fontSize: 14, color: C.grey });
  });
}

// ============================================================ 20 Conclusions
{
  const s = content("Conclusions");
  T(s, bullets([
    "Built a complete pipeline that predicts hourly rainfall intensity for Tirupati in 4 classes",
    `XGBoost is the best model: ${pct(meta.test_accuracy)} test accuracy, ${pct(meta.cv_accuracy_mean)} cross-validated, ahead of Random Forest, SVM and Decision Tree`,
    "Recent rain, mid/low cloud cover, humidity and temperature change are the most important parameters",
    "No data leakage: the rain of the hour being predicted is never an input",
    "A Streamlit app turns the model into a practical tool for farmers and planners",
    "Next: improve Heavy-rain recall and add more stations",
  ]), { x: 0.6, y: 1.5, w: 7.6, h: 5.3, fontSize: 18 });
  card(s, 8.6, 1.5, 4.1, 5.2, C.ink);
  T(s, pct(meta.test_accuracy), { x: 8.8, y: 2.0, w: 3.7, h: 1.0, fontSize: 48, bold: true, fontFace: HEAD, color: C.amber, align: "center" });
  T(s, "XGBoost accuracy", { x: 8.8, y: 3.0, w: 3.7, h: 0.45, fontSize: 16, color: C.white, align: "center" });
  T(s, "vs 67-83%", { x: 8.8, y: 4.0, w: 3.7, h: 0.8, fontSize: 32, bold: true, fontFace: HEAD, color: C.sky, align: "center" });
  T(s, "base paper (simpler binary task)", { x: 8.8, y: 4.8, w: 3.7, h: 0.8, fontSize: 15, color: C.white, align: "center" });
}

// ============================================================ 21 References
{
  const s = content("References");
  T(s, [
    "M. S. Pathan et al., \"A Systematic Analysis of Meteorological Parameters in Predicting Rainfall Events,\" IEEE Access, vol. 13, pp. 111529-111541, 2025.",
    "S. Manandhar, S. Dev, Y. H. Lee, Y. S. Meng and S. Winkler, \"A data-driven approach for accurate rainfall prediction,\" IEEE Trans. Geosci. Remote Sens., vol. 57, no. 11, pp. 9323-9331, 2019.",
    "T. Chen and C. Guestrin, \"XGBoost: A Scalable Tree Boosting System,\" Proc. 22nd ACM SIGKDD, pp. 785-794, 2016.",
    "S. M. Lundberg and S.-I. Lee, \"A Unified Approach to Interpreting Model Predictions,\" Proc. NeurIPS, 2017.",
    "I. Gad and D. Hosahalli, \"A comparative study of prediction and classification models on NCDC weather data,\" Int. J. Comput. Appl., vol. 44, no. 5, pp. 414-425, 2022.",
    "A. M. Bagirov and A. Mahmood, \"A comparative assessment of models to predict monthly rainfall in Australia,\" Water Resour. Manage., vol. 32, no. 5, pp. 1777-1794, 2018.",
    "M.-H. Yen et al., \"Application of the deep learning for the prediction of rainfall in southern Taiwan,\" Sci. Rep., vol. 9, 2019.",
    "H. Hersbach et al., \"The ERA5 global reanalysis,\" Q. J. R. Meteorol. Soc., vol. 146, pp. 1999-2049, 2020.",
  ].map((t, i, a) => ({ text: t, options: { bullet: { type: "number" }, breakLine: i < a.length - 1, paraSpaceAfter: 6 } })),
  { x: 0.6, y: 1.4, w: 12.1, h: 5.4, fontSize: 14 });
}

// ============================================================ 22 Thank you
{
  const s = pres.addSlide({ masterName: "DARK" });
  T(s, "Thank You", { x: 0.7, y: 2.4, w: 12, h: 1.3, fontFace: HEAD, fontSize: 60, bold: true, color: C.white });
  T(s, "Questions & Suggestions", { x: 0.7, y: 3.7, w: 12, h: 0.6, fontSize: 24, color: C.amber, italic: true });
}

pres.writeFile({ fileName: path.join(ROOT, "docs", "First_Review_Rainfall_Intensity_Prediction.pptx") })
  .then((f) => console.log("Saved", f));
