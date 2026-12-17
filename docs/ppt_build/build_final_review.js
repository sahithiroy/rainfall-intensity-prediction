// Final-review deck (same visual style as the first review).
// Run: node build_final_review.js
// Needs: outputs/metrics.json, outputs/paper_extra.json, models/meta.json, outputs/*.png,
//        docs/paper_build/fig_*.png, docs/ppt_build/screens/app_*.png
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..", "..");
const OUT = path.join(ROOT, "outputs");
const FIG = path.join(ROOT, "docs", "paper_build");
const SCR = path.join(__dirname, "screens");
const metrics = JSON.parse(fs.readFileSync(path.join(OUT, "metrics.json"), "utf8"));
const extra = JSON.parse(fs.readFileSync(path.join(OUT, "paper_extra.json"), "utf8"));
const meta = JSON.parse(fs.readFileSync(path.join(ROOT, "models", "meta.json"), "utf8"));
const R = metrics.xgb_report;
const pct = (v, d = 2) => (v * 100).toFixed(d) + "%";

function pngSize(f) { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; }
function fit(s, f, x, y, w, h) {           // image inside a box, aspect kept, centred
  const [pw, ph] = pngSize(f); const r = Math.min(w / pw, h / ph);
  const iw = pw * r, ih = ph * r;
  s.addImage({ path: f, x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih });
}

const C = { ink: "16283A", teal: "1F7A8C", sky: "BFDBF7", mist: "EEF4F8", amber: "F2A541",
            white: "FFFFFF", grey: "5A6B7B", tealLight: "E3F1F3", amberLight: "FBE7C6", green: "2E7D4F" };
const HEAD = "Cambria", BODY = "Calibri";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.title = "Rainfall Intensity Prediction using XGBoost - Final Review";
pres.author = "Batch 11, Dept. of CSE, SVCE Tirupati";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.white },
  objects: [
    { text: { text: "Batch 11  |  Dept. of CSE, SVCE Tirupati  |  Final Review",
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
const stat = (s, x, y, w, h, v, l, dark) => {
  card(s, x, y, w, h, dark ? C.ink : C.mist);
  T(s, v, { x: x + 0.2, y: y + 0.1, w: w - 0.4, h: h * 0.55, fontSize: 36, bold: true, fontFace: HEAD,
            color: dark ? C.amber : C.teal, valign: "middle" });
  T(s, l, { x: x + 0.2, y: y + h * 0.6, w: w - 0.4, h: h * 0.36, fontSize: 14, color: dark ? C.white : C.grey });
};
const chartStyle = (o) => Object.assign({
  titleFontSize: 14, titleColor: C.ink, titleFontFace: "+mn-lt", showValue: true, dataLabelFontSize: 12,
  dataLabelFormatCode: "0.0", dataLabelColor: C.ink, dataLabelFontFace: "+mn-lt", valAxisLabelColor: C.grey,
  catAxisLabelColor: C.ink, catAxisLabelFontSize: 13, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  valAxisLabelFontSize: 12, valGridLine: { color: "E1E8EE", size: 0.5 }, catGridLine: { style: "none" },
  legendFontFace: "+mn-lt", legendFontSize: 12, legendColor: C.ink }, o);

const pers = extra.random_split_persistence, ch = extra.chrono;
const row = (m, f) => metrics.comparison.find((r) => r.model === m && r.features === f);

// ============================================================ 1 Title
{
  const s = pres.addSlide({ masterName: "DARK" });
  T(s, "SRI VENKATESWARA COLLEGE OF ENGINEERING, TIRUPATI (AUTONOMOUS)", { x: 0.7, y: 0.45, w: 12, h: 0.45,
    fontSize: 14, color: C.sky, bold: true });
  T(s, "Department of Computer Science and Engineering  |  Academic Year 2026-27  |  Batch No. 11",
    { x: 0.7, y: 0.9, w: 12, h: 0.45, fontSize: 13, color: C.sky });
  T(s, "Machine Learning-Based Rainfall Intensity Prediction using Meteorological Parameters",
    { x: 0.7, y: 1.65, w: 11.6, h: 1.75, fontFace: HEAD, fontSize: 38, bold: true, color: C.white });
  T(s, "Final Review: explainable XGBoost for hourly rainfall intensity in Tirupati",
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
  s.addNotes("Introduce the team and guide. One line: we predict HOW HEAVILY it will rain in the current hour, not just whether it rains.");
}

// ============================================================ 2 Agenda
{
  const s = content("Agenda");
  const items = ["Abstract and Introduction", "Literature Review", "Existing and Proposed System",
    "Progress since First Review", "Architecture and Modules", "Dataset and Features", "Algorithms and Implementation",
    "UML Diagrams", "Testing", "Results and Explainability", "Output Screens", "Conclusion, Future Work, References"];
  items.forEach((t, i) => {
    const col = i < 6 ? 0 : 1, r = col ? i - 6 : i;
    const x = 0.9 + col * 6.1, y = 1.55 + r * 0.85;
    circle(s, x, y, 0.55, String(i + 1), col ? C.amber : C.teal, col ? C.ink : C.white);
    T(s, t, { x: x + 0.75, y: y + 0.03, w: 5.35, h: 0.5, fontSize: 18, valign: "middle" });
  });
}

// ============================================================ 3 Abstract
{
  const s = content("Abstract", "Summarise in your own words; don't read it out.");
  card(s, 0.6, 1.45, 8.2, 5.3);
  T(s, "Most rainfall-prediction studies only say whether it will rain. This project predicts rainfall " +
    "INTENSITY, the rain rate in mm per hour, in four classes: No Rain, Light, Moderate and Heavy. " +
    `Eight years (2018-2025) of hourly ERA5 weather data for Tirupati (${meta.n_hours.toLocaleString("en-IN")} hours) ` +
    "are cleaned and turned into 38 leakage-free features. XGBoost is compared with Decision Tree, SVM and " +
    `Random Forest. XGBoost is best: ${pct(meta.test_accuracy)} test accuracy and ${pct(meta.cv_accuracy_mean)} ` +
    `in 5-fold cross-validation, ahead of the majority (${pct(meta.baseline_accuracy)}) and persistence ` +
    `(${pct(pers.accuracy)}) baselines. Trained on 2018-2023 and tested on 2024-2025 it still scores ` +
    `${pct(ch.xgboost.accuracy)}. SHAP explains each prediction, and a Streamlit web app makes the model usable.`,
    { x: 0.9, y: 1.65, w: 7.6, h: 4.95, fontSize: 17, lineSpacingMultiple: 1.1 });
  stat(s, 9.2, 1.45, 3.5, 1.6, pct(meta.test_accuracy), "XGBoost test accuracy", true);
  stat(s, 9.2, 3.25, 3.5, 1.6, pct(ch.xgboost.accuracy), "on unseen years 2024-25");
  stat(s, 9.2, 5.05, 3.5, 1.6, "4", "intensity classes");
}

// ============================================================ 4 Introduction & objectives
{
  const s = content("Introduction, Problem Statement and Objectives");
  T(s, "Why intensity?", { x: 0.6, y: 1.4, w: 6, h: 0.5, fontSize: 21, bold: true, color: C.teal, fontFace: HEAD });
  T(s, bullets([
    "Tirupati gets rain from the south-west and north-east monsoons and pre-monsoon storms",
    "Light rain helps crops; a few hours of heavy rain floods streets and damages harvests",
    "Rain/no-rain forecasts do not tell farmers or planners how to act",
  ]), { x: 0.6, y: 1.95, w: 6.0, h: 2.6, fontSize: 17 });
  card(s, 0.6, 4.7, 6.0, 2.0, C.amberLight);
  T(s, [{ text: "Problem statement: ", options: { bold: true } },
        { text: "Given the weather observed this hour and rain in the hours before, classify this hour's rainfall " +
                "intensity as No Rain, Light, Moderate or Heavy, accurately and with an explanation." }],
    { x: 0.85, y: 4.85, w: 5.5, h: 1.7, fontSize: 16, valign: "middle" });
  T(s, "Objectives", { x: 7.0, y: 1.4, w: 5.7, h: 0.5, fontSize: 21, bold: true, color: C.ink, fontFace: HEAD });
  const obj = ["Collect 8 years of hourly weather data", "Engineer leakage-free features",
               "Build an XGBoost classifier", "Compare with DT, SVM and RF", "Explain predictions with SHAP",
               "Deploy as a web application"];
  obj.forEach((t, i) => {
    const y = 2.0 + i * 0.78;
    circle(s, 7.0, y, 0.55, String(i + 1), i % 2 ? C.amber : C.teal, i % 2 ? C.ink : C.white);
    T(s, t, { x: 7.75, y: y + 0.03, w: 5.0, h: 0.5, fontSize: 17, valign: "middle" });
  });
}

// ============================================================ 5 Literature
{
  const s = content("Literature Review");
  const rows = [
    ["1", "Pathan et al., IEEE Access 2025 (base paper)", "CART, SVM, KNN, DNN, LSTM, 1D-CNN", "Binary, daily; 67-83%; no humidity, pressure, cloud"],
    ["2", "Manandhar et al., IEEE TGRS 2019", "Feature analysis + ML classifier", "PWV and radiation key; 79.6%"],
    ["3", "Macabiog & Dela Cruz, HNICEM 2019", "LDA, CART, SVM, ANN, KNN", "KNN best, 81%; binary"],
    ["4", "Gad & Hosahalli, IJCA 2022", "LR, SVM, CART, KNN, RF, XGBoost, ANN", "Tree ensembles and XGBoost among best"],
    ["5", "Bagirov & Mahmood, WRM 2018", "SVR, MLR, KNN, ANN", "Monthly; not for short-range intensity"],
    ["6", "Yen et al., Sci. Rep. 2019", "Echo State Network", "Pressure and humidity most influential"],
  ];
  s.addTable([hdrRow(["#", "Authors / Year", "Method", "Finding / Gap"]), ...rows],
    tableOpts({ x: 0.6, y: 1.4, w: 12.1, colW: [0.5, 3.8, 3.6, 4.2], fontSize: 14, rowH: 0.66 }));
  T(s, "Gap: no study predicts hourly rainfall INTENSITY with an explainable model and a usable interface.",
    { x: 0.6, y: 6.35, w: 12.1, h: 0.45, fontSize: 16, italic: true, color: C.teal, bold: true });
}

// ============================================================ 6 Existing vs proposed
{
  const s = content("Existing System vs Proposed System");
  const rows = [
    ["Output", "Rain / no rain", "4 intensity classes (mm/h)"],
    ["Resolution", "Daily", "Hourly"],
    ["Parameters", "Up to 11; no humidity, pressure, cloud", "38 features incl. humidity, pressure, 3 cloud layers"],
    ["Best model", "CART / SVM / LSTM", "XGBoost (compared with DT, SVM, RF)"],
    ["Accuracy", "67-83%", `${pct(meta.test_accuracy)} (4-class task)`],
    ["Validation", "Single 80/20 split", "80/20 + 5-fold CV + baselines + unseen years"],
    ["Explainability", "None", "SHAP for every prediction"],
    ["End-user tool", "None", "Streamlit web application"],
  ];
  s.addTable([hdrRow(["Aspect", "Existing (base paper)", "Proposed (this project)"]),
              ...rows.map((r) => [{ text: r[0], options: { bold: true } }, { text: r[1] },
                                  { text: r[2], options: { color: C.green, bold: true } }])],
    tableOpts({ x: 0.6, y: 1.4, w: 12.1, colW: [2.4, 4.4, 5.3], fontSize: 16, rowH: 0.6 }));
}

// ============================================================ 7 Progress since first review
{
  const s = content("Progress since the First Review");
  const done = [
    ["Time-based validation", `Train 2018-23, test 2024-25: ${pct(ch.xgboost.accuracy)}`],
    ["Persistence baseline", `XGBoost beats "same as last hour" by ${((meta.test_accuracy - pers.accuracy) * 100).toFixed(1)} points`],
    ["Error analysis", "Errors sit at class boundaries; Heavy recall is the weak spot"],
    ["Automated testing", "13 test cases, all passing (pytest)"],
    ["Live mode in the app", "Current weather from the free Open-Meteo API, no key"],
    ["Documentation", "Project report (Word + PDF) and IEEE-style research paper"],
  ];
  done.forEach(([h, d], i) => {
    const col = i % 2, r = Math.floor(i / 2);
    const x = 0.6 + col * 6.15, y = 1.45 + r * 1.78;
    card(s, x, y, 5.95, 1.58, col ? C.tealLight : C.mist);
    circle(s, x + 0.25, y + 0.42, 0.72, "✓", C.green);
    T(s, [{ text: h, options: { bold: true, fontSize: 19, breakLine: true } },
          { text: d, options: { fontSize: 15, color: C.grey } }], { x: x + 1.2, y: y + 0.2, w: 4.6, h: 1.2, valign: "middle" });
  });
}

// ============================================================ 8 Architecture
{
  const s = content("System Architecture", "Data layer -> model layer -> presentation layer.");
  fit(s, path.join(OUT, "architecture.png"), 0.6, 1.35, 12.1, 5.5);
}

// ============================================================ 9 Modules
{
  const s = content("Module Description");
  const mods = [
    ["Data Collection", "fetch_data.py: 8 years of hourly Tirupati weather from Open-Meteo (ERA5)"],
    ["Pre-processing", "Remove duplicates, interpolate gaps, clip outliers"],
    ["Feature Engineering", "Cyclic time, 1h/3h tendencies, dew-point depression, rain history"],
    ["Target Creation", "Rain rate (mm/h) to No Rain / Light / Moderate / Heavy (AMS)"],
    ["Feature Selection", "Average rank of correlation, MI, RF and XGBoost importance"],
    ["Model Training", "XGBoost + DT, SVM, RF; 80/20 split; 5-fold CV"],
    ["Evaluation & XAI", "Accuracy, P, R, F1, confusion matrix, baselines, SHAP"],
    ["Web Application", "app.py: sliders or live weather in; class, advice, next hours out"],
  ];
  mods.forEach(([h, d], i) => {
    const col = i % 2, r = Math.floor(i / 2);
    const x = 0.6 + col * 6.15, y = 1.45 + r * 1.33;
    card(s, x, y, 5.95, 1.18);
    circle(s, x + 0.2, y + 0.27, 0.64, String(i + 1));
    T(s, [{ text: h, options: { bold: true, fontSize: 17, breakLine: true } },
          { text: d, options: { fontSize: 14, color: C.grey } }], { x: x + 1.05, y: y + 0.08, w: 4.75, h: 1.05 });
  });
}

// ============================================================ 10 Dataset
{
  const s = content("Dataset and Intensity Classes");
  const cnt = [58529, 10700, 762, 113], tot = cnt.reduce((a, b) => a + b);
  const names = ["No Rain", "Light", "Moderate", "Heavy"], rate = ["< 0.1", "0.1 - 2.5", "2.5 - 7.6", "> 7.6"];
  s.addTable([hdrRow(["Class", "Rain rate (mm/h)", "Hours", "Share"]),
              ...names.map((n, i) => [n, rate[i], cnt[i].toLocaleString("en-IN"), (100 * cnt[i] / tot).toFixed(2) + "%"]),
              ["Total", "", tot.toLocaleString("en-IN"), "100%"].map((t) => ({ text: t, options: { bold: true } }))],
    tableOpts({ x: 0.6, y: 1.45, w: 7.0, colW: [1.8, 2.2, 1.6, 1.4], fontSize: 16, rowH: 0.55, align: "center" }));
  T(s, bullets([
    "Source: ERA5 reanalysis via Open-Meteo API (free, no key)",
    "Tirupati (13.63 N, 79.42 E), 1 Jan 2018 - 31 Dec 2025",
    "14 hourly variables: temperature, humidity, dew point, pressure, 4 cloud layers, wind, gusts, radiation, VPD, rain",
  ]), { x: 0.6, y: 5.0, w: 7.0, h: 1.9, fontSize: 15 });
  stat(s, 8.1, 1.45, 4.6, 1.6, "83.5%", "of hours are dry", true);
  stat(s, 8.1, 3.25, 4.6, 1.6, "113", "Heavy hours in 8 years (0.16%)");
  stat(s, 8.1, 5.05, 4.6, 1.6, "70,104", "hours after cleaning");
}

// ============================================================ 11 Feature engineering
{
  const s = content("Feature Engineering: 38 Inputs");
  const rows = [
    ["Raw meteorological", "temperature, humidity, dew point, pressure, total/low/mid/high cloud, wind speed, gusts, radiation, VPD", "12"],
    ["Cyclic encoding", "hour, month, wind direction as sin and cos", "6"],
    ["Moisture", "dew-point depression (T - Td): small = near saturation", "1"],
    ["Tendencies", "1h and 3h change of pressure, humidity, cloud, low cloud, temperature; 1h change of gusts", "11"],
    ["Previous hour", "humidity, cloud cover, radiation at t-1", "3"],
    ["Rain history", "rain at t-1, t-2, t-3; totals over the previous 6 h and 24 h", "5"],
  ];
  s.addTable([hdrRow(["Group", "Features", "Count"]), ...rows],
    tableOpts({ x: 0.6, y: 1.4, w: 12.1, colW: [2.6, 8.4, 1.1], fontSize: 15, rowH: 0.62 }));
  card(s, 0.6, 6.0, 12.1, 0.8, C.amberLight);
  T(s, [{ text: "No data leakage: ", options: { bold: true } },
        { text: "the rain of the hour being predicted is never an input; all rain features use hours before it (checked by test TC05)." }],
    { x: 0.85, y: 6.05, w: 11.6, h: 0.7, fontSize: 15, valign: "middle" });
}

// ============================================================ 12 Algorithms
{
  const s = content("Algorithms Used");
  const algs = [
    ["Decision Tree", "CART, max depth 12", "Simple, readable rules; overfits easily"],
    ["SVM", "RBF kernel, C = 10", "Strong margins; slow on large data (15k-hour sample)"],
    ["Random Forest", "400 trees", "Averages many trees; robust"],
    ["XGBoost", "800 trees, depth 7, lr 0.05", "Gradient-boosted trees with regularisation: proposed model"],
  ];
  algs.forEach(([h, p, d], i) => {
    const y = 1.45 + i * 1.32, hl = i === 3;
    card(s, 0.6, y, 6.9, 1.15, hl ? C.amberLight : C.mist);
    T(s, [{ text: h + "  ", options: { bold: true, fontSize: 18 } }, { text: p, options: { fontSize: 14, color: C.teal, breakLine: true } },
          { text: d, options: { fontSize: 14, color: C.grey } }], { x: 0.85, y: y + 0.1, w: 6.5, h: 0.95, valign: "middle" });
  });
  card(s, 7.8, 1.45, 4.9, 5.1, C.ink);
  T(s, "How XGBoost learns", { x: 8.05, y: 1.6, w: 4.4, h: 0.45, fontSize: 18, bold: true, color: C.amber });
  T(s, [
    { text: "Each new tree corrects the errors of the trees before it.", options: { breakLine: true } },
    { text: " ", options: { breakLine: true } },
    { text: "Objective = Σ loss(y, ŷ) + Σ Ω(tree)", options: { fontFace: "Cambria Math", color: C.sky, breakLine: true } },
    { text: "Ω = γ·leaves + ½λ·||w||²", options: { fontFace: "Cambria Math", color: C.sky, breakLine: true } },
    { text: " ", options: { breakLine: true } },
    { text: "Softmax turns the 4 tree scores into class probabilities; the largest wins.", options: { breakLine: true } },
    { text: " ", options: { breakLine: true } },
    { text: "SHAP splits each prediction into the contribution of every feature." },
  ], { x: 8.05, y: 2.15, w: 4.45, h: 4.2, fontSize: 15, color: C.white });
}

// ============================================================ 13 Requirements
{
  const s = content("Hardware and Software Requirements");
  const blocks = [
    ["Hardware", ["Processor: Intel Core i5 / AMD Ryzen 5 or above", "RAM: 8 GB minimum (16 GB recommended)",
                  "Storage: 5 GB free", "Internet for data download and live mode"]],
    ["Software", ["OS: Windows 10/11 or Linux", "Python 3.10+ (Anaconda)",
                  "pandas, numpy, scikit-learn, xgboost, shap", "matplotlib, seaborn, streamlit, pytest",
                  "Open-Meteo Forecast API (free, no key)", "VS Code / Jupyter Notebook; web browser"]],
  ];
  blocks.forEach(([h, items], i) => {
    const x = 0.6 + i * 6.2;
    card(s, x, 1.45, 5.9, 5.3, i ? C.tealLight : C.mist);
    circle(s, x + 0.3, 1.65, 0.7, i ? "SW" : "HW", i ? C.teal : C.ink);
    T(s, h, { x: x + 1.2, y: 1.75, w: 4.4, h: 0.55, fontSize: 22, bold: true, color: C.ink, fontFace: HEAD });
    T(s, bullets(items), { x: x + 0.3, y: 2.65, w: 5.3, h: 3.9, fontSize: 18 });
  });
}

// ============================================================ 14-17 UML
[["UML: Use Case Diagram", "uml_use_case.png", "User predicts manually or in live mode (Open-Meteo); admin collects data and trains."],
 ["UML: Class Diagram", "uml_class.png", "One class per module; LiveWeatherClient reuses add_features()."],
 ["UML: Sequence Diagram", "uml_sequence.png", "Manual or live input (alt), then features, prediction and result."],
 ["UML: Activity Diagram", "uml_activity.png", "End-to-end workflow, with the live-mode decision in the app."]].forEach(([t, f, n]) => {
  const s = content(t, n);
  fit(s, path.join(OUT, f), 0.6, 1.35, 12.1, 5.5);
});

// ============================================================ 18 Implementation
{
  const s = content("Implementation");
  const steps = [
    ["fetch_data.py", "Open-Meteo API: 2018-2025, 14 hourly variables"],
    ["preprocess.py", "Cleaning, 38 features, AMS intensity classes"],
    ["train.py", "Ranks features, trains 4 models, SHAP, saves model"],
    ["live.py", "Open-Meteo Forecast API: live weather, same features"],
    ["app.py", "Streamlit UI: manual or live mode; predicts"],
    ["tests/test_pipeline.py", "13 automated test cases (pytest)"],
  ];
  steps.forEach(([f, d], i) => {
    const y = 1.45 + i * 0.9;
    card(s, 0.6, y, 6.3, 0.8);
    T(s, [{ text: f, options: { bold: true, color: C.teal, fontSize: 16, fontFace: "Courier New", breakLine: true } },
          { text: d, options: { fontSize: 14 } }], { x: 0.85, y: y + 0.03, w: 5.9, h: 0.74, valign: "middle" });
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
  T(s, "Run the app: streamlit run app.py", { x: 7.2, y: 6.5, w: 5.5, h: 0.35, fontSize: 13, italic: true, color: C.grey });
}

// ============================================================ 19 Testing
{
  const s = content("Testing: 13 Test Cases, All Passed");
  const tc = [
    ["TC01", "Class boundaries 0.1 / 2.5 / 7.6 mm/h"], ["TC02", "Raw data complete: 70,128 unique hours"],
    ["TC03", "No missing values after cleaning"], ["TC04", "Humidity within 0-100%"],
    ["TC05", "No target leakage in features"], ["TC06", "All four classes present"],
    ["TC07", "Probabilities valid (4 values, sum to 1)"], ["TC08", "Reported 92.78% accuracy reproducible"],
    ["TC09", "Typical dry weather gives No Rain"], ["TC10", "Stormy weather gives Moderate or Heavy"],
    ["TC11", "Web app runs without errors"], ["TC12", "Live features match training features"],
    ["TC13", "Web app in live mode (simulated API)"],
  ];
  const half = (a) => a.map(([id, d]) => [{ text: id, options: { bold: true } }, d,
                                          { text: "Pass", options: { bold: true, color: C.green } }]);
  const opts = (x) => tableOpts({ x, y: 1.4, w: 5.95, colW: [0.95, 4.0, 1.0], fontSize: 14, rowH: 0.56 });
  s.addTable([hdrRow(["ID", "Test case", "Result"]), ...half(tc.slice(0, 7))], opts(0.6));
  s.addTable([hdrRow(["ID", "Test case", "Result"]), ...half(tc.slice(7))], opts(6.75));
  T(s, "Unit, integration and system tests with pytest: 13 passed. TC12-13 need no internet.", { x: 6.75, y: 5.5, w: 5.95, h: 0.8, fontSize: 15, italic: true, color: C.teal });
}

// ============================================================ 20 Results: accuracy chart
{
  const s = content("Results: Model Comparison");
  const order = ["Decision Tree", "SVM", "Random Forest", "XGBoost"];
  s.addChart(pres.charts.BAR, [
    { name: "All 38 features", labels: order, values: order.map((m) => +(row(m, "All").accuracy * 100).toFixed(2)) },
    { name: "Top-20 features", labels: order, values: order.map((m) => +(row(m, "Selected").accuracy * 100).toFixed(2)) },
  ], chartStyle({ x: 0.6, y: 1.4, w: 7.4, h: 5.4, barDir: "col", barGapWidthPct: 60, showTitle: true,
    title: "Test accuracy (%)", chartColors: [C.teal, "9AA5B1"], dataLabelPosition: "outEnd",
    valAxisMinVal: 85, valAxisMaxVal: 95, showLegend: true, legendPos: "b" }));
  stat(s, 8.4, 1.45, 4.3, 1.6, pct(meta.test_accuracy), "XGBoost test accuracy (best)", true);
  stat(s, 8.4, 3.25, 4.3, 1.6, pct(meta.cv_accuracy_mean), `5-fold CV (± ${(meta.cv_accuracy_std * 100).toFixed(2)})`);
  stat(s, 8.4, 5.05, 4.3, 1.6, meta.f1_weighted.toFixed(3), "weighted F1-score");
  s.addNotes("Using all features is better for every model, as in the base paper. XGBoost wins on both accuracy and macro-F1.");
}

// ============================================================ 21 Results: table
{
  const s = content("Results: All Metrics");
  const rows = metrics.comparison.map((r) => {
    const isBest = r.model === "XGBoost" && r.features === "All";
    const o = isBest ? { bold: true, fill: { color: C.amberLight } } : {};
    return [r.model, r.features === "All" ? "All (38)" : "Top-20", pct(r.accuracy),
            r.precision_w.toFixed(3), r.recall_w.toFixed(3), r.f1_w.toFixed(3), r.f1_macro.toFixed(3)]
      .map((t) => ({ text: t, options: o }));
  });
  const g = { color: C.grey, italic: true };
  rows.push(["Majority baseline", "-", pct(meta.baseline_accuracy), "-", "-", "-", "-"].map((t) => ({ text: t, options: g })));
  rows.push(["Persistence baseline", "-", pct(pers.accuracy), "-", "-", pers.f1_w.toFixed(3), pers.f1_macro.toFixed(3)]
    .map((t) => ({ text: t, options: g })));
  s.addTable([hdrRow(["Model", "Features", "Accuracy", "Precision (w)", "Recall (w)", "F1 (w)", "F1 (macro)"]), ...rows],
    tableOpts({ x: 0.6, y: 1.4, w: 12.1, colW: [2.6, 1.6, 1.6, 1.6, 1.5, 1.4, 1.8], fontSize: 14, rowH: 0.47, align: "center" }));
}

// ============================================================ 22 Confusion matrix & per class
{
  const s = content("Results: Per-Class Performance");
  fit(s, path.join(FIG, "fig_cm.png"), 0.6, 1.35, 5.6, 5.5);
  const cls = meta.class_names;
  s.addTable([hdrRow(["Class", "Precision", "Recall", "F1", "Test hours"]),
              ...cls.map((c) => [c, R[c].precision.toFixed(3), R[c].recall.toFixed(3), R[c]["f1-score"].toFixed(3),
                                 String(R[c].support.toLocaleString("en-IN"))])],
    tableOpts({ x: 6.6, y: 1.45, w: 6.1, colW: [1.5, 1.2, 1.1, 1.0, 1.3], fontSize: 15, rowH: 0.5, align: "center" }));
  T(s, bullets([
    "No Rain and Light are handled well",
    "Errors are almost always one class away (only 6 of 14,021 hours are off by two)",
    "90% of missed Light hours had at most 0.3 mm/h, right at the boundary",
    "Heavy: only ~90 training examples; 17 of 23 test hours predicted as Moderate",
  ]), { x: 6.6, y: 4.2, w: 6.1, h: 2.6, fontSize: 15 });
}

// ============================================================ 23 Robustness
{
  const s = content("Results: Baselines and Unseen Years");
  s.addChart(pres.charts.BAR, [{ name: "Accuracy (%)", labels: ["Majority", "Persistence", "XGBoost"],
    values: [+(ch.majority * 100).toFixed(2), +(ch.persistence.accuracy * 100).toFixed(2), +(ch.xgboost.accuracy * 100).toFixed(2)] }],
    chartStyle({ x: 0.6, y: 1.4, w: 6.6, h: 5.4, barDir: "col", showTitle: true,
      title: "Trained on 2018-2023, tested on 2024-2025 (%)", chartColors: ["9AA5B1", C.amber, C.teal],
      invertedColors: ["9AA5B1", C.amber, C.teal], dataLabelPosition: "outEnd", valAxisMinVal: 80,
      valAxisMaxVal: 95, showLegend: false, barGapWidthPct: 70 }));
  const pts = [
    ["Is it just luck of the split?", `No. On future years 2024-25 accuracy is ${pct(ch.xgboost.accuracy)}, only ${((meta.test_accuracy - ch.xgboost.accuracy) * 100).toFixed(2)} points lower.`],
    ["Is it just 'same as last hour'?", `No. Persistence scores ${pct(ch.persistence.accuracy)}; XGBoost adds ${((ch.xgboost.accuracy - ch.persistence.accuracy) * 100).toFixed(1)} points.`],
    ["Honest weakness", `Persistence catches more Heavy hours (recall ${pers.recall_per_class[3].toFixed(2)} vs ${R.Heavy.recall.toFixed(2)}).`],
  ];
  pts.forEach(([h, d], i) => {
    const y = 1.45 + i * 1.8;
    card(s, 7.6, y, 5.1, 1.6, i === 2 ? C.amberLight : C.mist);
    T(s, [{ text: h, options: { bold: true, fontSize: 17, breakLine: true } }, { text: d, options: { fontSize: 15, color: C.ink } }],
      { x: 7.8, y: y + 0.12, w: 4.7, h: 1.4, valign: "middle" });
  });
}

// ============================================================ 24 SHAP
{
  const s = content("Explainability: What Drives Heavy Rain (SHAP)");
  fit(s, path.join(FIG, "fig_shap.png"), 0.6, 1.35, 6.0, 5.5);
  const drv = [
    ["Rain in the previous hour", "rain systems persist"],
    ["Falling temperature", "rain-cooled air"],
    ["High low- and high-level cloud", "deep convective cloud"],
    ["Strong wind gusts", "storm outflow"],
    ["Small dew-point depression", "air close to saturation"],
  ];
  drv.forEach(([h, d], i) => {
    const y = 1.45 + i * 1.03;
    card(s, 7.0, y, 5.7, 0.88);
    circle(s, 7.15, y + 0.16, 0.56, String(i + 1), i % 2 ? C.amber : C.teal, i % 2 ? C.ink : C.white);
    T(s, [{ text: h, options: { bold: true } }, { text: ": " + d, options: { color: C.grey } }],
      { x: 7.85, y: y + 0.05, w: 4.75, h: 0.78, fontSize: 15, valign: "middle" });
  });
  T(s, "Red dots on the right: high values push towards Heavy.", { x: 7.0, y: 6.6, w: 5.7, h: 0.35, fontSize: 13, italic: true, color: C.grey });
}

// ============================================================ 25-26 Output screens
[["Output Screen 1: Typical Dry Hour", "app_norain.png", "Default (median) weather: No Rain with 99% confidence and the matching advice."],
 ["Output Screen 2: Stormy Hour", "app_storm.png", "Humidity and all cloud layers at 100%, strong gusts and heavy recent rain: Moderate rain, 82% confidence."],
 ["Output Screen 3: Live Mode", "app_live.png", "Live (Open-Meteo): current Tirupati weather fetched automatically (17 Dec 2026, 18:00 IST); No Rain."],
 ["Output Screen 4: Live Mode, Next Hours", "app_live_next.png", "Outlook for the next 6 hours from forecast inputs, and the live values the model received."]]
  .forEach(([t, f, cap]) => {
    const s = content(t);
    fit(s, path.join(SCR, f), 0.6, 1.3, 12.1, 5.0);
    T(s, cap, { x: 0.6, y: 6.4, w: 12.1, h: 0.45, fontSize: 15, italic: true, color: C.teal, align: "center" });
  });

// ============================================================ 27 Comparison with base paper
{
  const s = content("Comparison with the Base Paper");
  s.addChart(pres.charts.BAR, [{ name: "Accuracy (%)", labels: ["Pathan et al. (best)", "Manandhar et al.", "Macabiog et al.", "This project"],
    values: [83, 79.6, 81, +(meta.test_accuracy * 100).toFixed(1)] }],
    chartStyle({ x: 0.6, y: 1.4, w: 7.4, h: 5.4, barDir: "bar", showTitle: true, title: "Reported accuracy (%)",
      chartColors: ["9AA5B1", "9AA5B1", "9AA5B1", C.teal], invertedColors: ["9AA5B1", "9AA5B1", "9AA5B1", C.teal],
      dataLabelPosition: "outEnd", valAxisMinVal: 0, valAxisMaxVal: 100, showLegend: false }));
  T(s, bullets([
    "Previous studies: binary rain / no-rain",
    "This project: 4 intensity classes, a harder task, and still higher accuracy",
    "Adds hourly resolution, humidity, pressure and cloud layers",
    "Adds explanation (SHAP) and a usable app",
    "Different data and places, so the comparison is indicative",
  ]), { x: 8.3, y: 1.6, w: 4.4, h: 5.2, fontSize: 16 });
}

// ============================================================ 28 Limitations
{
  const s = content("Limitations");
  const lim = [
    ["Heavy-rain recall is low", `${R.Heavy.recall.toFixed(2)}: only 113 Heavy hours in 8 years`],
    ["Reanalysis, not rain gauges", "ERA5 (~31 km grid) smooths short intense storms"],
    ["Single location", "Trained and tested on Tirupati only"],
    ["Nowcasting, not forecasting", "Estimates the current hour; no lead time yet"],
  ];
  lim.forEach(([h, d], i) => {
    const col = i % 2, r = Math.floor(i / 2);
    const x = 0.6 + col * 6.15, y = 1.6 + r * 2.6;
    card(s, x, y, 5.95, 2.3, C.amberLight);
    circle(s, x + 0.3, y + 0.3, 0.7, "!", C.amber, C.ink);
    T(s, h, { x: x + 0.3, y: y + 1.1, w: 5.4, h: 0.5, bold: true, fontSize: 19 });
    T(s, d, { x: x + 0.3, y: y + 1.6, w: 5.4, h: 0.6, fontSize: 15, color: C.grey });
  });
}

// ============================================================ 29 Conclusion
{
  const s = content("Conclusion");
  T(s, bullets([
    "Built a complete, tested pipeline that predicts hourly rainfall intensity for Tirupati in 4 classes",
    `XGBoost is the best model: ${pct(meta.test_accuracy)} test, ${pct(meta.cv_accuracy_mean)} cross-validated, ${pct(ch.xgboost.accuracy)} on unseen years`,
    "Beats Random Forest, SVM, Decision Tree and both baselines",
    "Recent rain, cooling, deep cloud, gusts and saturated air drive heavy-rain predictions (SHAP)",
    "No data leakage; 13 automated tests pass",
    "Delivered: web app with free live mode, project report and research paper",
  ]), { x: 0.6, y: 1.5, w: 7.6, h: 5.3, fontSize: 18 });
  card(s, 8.6, 1.5, 4.1, 5.2, C.ink);
  T(s, pct(meta.test_accuracy), { x: 8.8, y: 2.0, w: 3.7, h: 1.0, fontSize: 48, bold: true, fontFace: HEAD, color: C.amber, align: "center" });
  T(s, "4-class accuracy", { x: 8.8, y: 3.0, w: 3.7, h: 0.45, fontSize: 16, color: C.white, align: "center" });
  T(s, "vs 67-83%", { x: 8.8, y: 4.0, w: 3.7, h: 0.8, fontSize: 32, bold: true, fontFace: HEAD, color: C.sky, align: "center" });
  T(s, "base paper (binary task)", { x: 8.8, y: 4.8, w: 3.7, h: 0.8, fontSize: 15, color: C.white, align: "center" });
}

// ============================================================ 30 Future
{
  const s = content("Future Enhancements");
  const fe = [
    ["Better Heavy-rain recall", "Class weights, focal loss, probability threshold tuning"],
    ["Forecast ahead", "Predict 1-6 hours ahead instead of the current hour"],
    ["Ground truth", "Validate against rain gauges and Doppler radar"],
    ["More stations", "Extend across Andhra Pradesh for more heavy-rain examples"],
    ["Validate live outlook", "Compare next-6-hour predictions with observed rain"],
    ["Deep learning", "Compare with LSTM / temporal CNN on hourly sequences"],
  ];
  fe.forEach(([h, d], i) => {
    const col = i % 3, r = Math.floor(i / 3);
    const x = 0.6 + col * 4.1, y = 1.5 + r * 2.65;
    card(s, x, y, 3.9, 2.4, r ? C.tealLight : C.mist);
    circle(s, x + 0.25, y + 0.25, 0.65, String(i + 1), r ? C.amber : C.teal, r ? C.ink : C.white);
    T(s, h, { x: x + 0.25, y: y + 1.0, w: 3.4, h: 0.45, bold: true, fontSize: 18 });
    T(s, d, { x: x + 0.25, y: y + 1.45, w: 3.4, h: 0.85, fontSize: 14, color: C.grey });
  });
}

// ============================================================ 31 Deliverables
{
  const s = content("Project Deliverables");
  const del = [
    ["Source code", "fetch_data.py, preprocess.py, train.py, live.py, app.py, tests"],
    ["Trained model", "xgb_model.json + meta.json"],
    ["Web application", "Streamlit app (streamlit run app.py)"],
    ["Project report", "49 pages, Word and PDF"],
    ["Research paper", "IEEE two-column, 5 pages, Word and PDF"],
    ["Presentations", "First review and final review decks"],
  ];
  del.forEach(([h, d], i) => {
    const col = i % 2, r = Math.floor(i / 2);
    const x = 0.6 + col * 6.15, y = 1.45 + r * 1.78;
    card(s, x, y, 5.95, 1.58, col ? C.tealLight : C.mist);
    circle(s, x + 0.25, y + 0.42, 0.72, String(i + 1), col ? C.amber : C.teal, col ? C.ink : C.white);
    T(s, [{ text: h, options: { bold: true, fontSize: 19, breakLine: true } },
          { text: d, options: { fontSize: 15, color: C.grey } }], { x: x + 1.2, y: y + 0.2, w: 4.6, h: 1.2, valign: "middle" });
  });
}

// ============================================================ 32 References
{
  const s = content("References");
  T(s, [
    "M. S. Pathan et al., \"A Systematic Analysis of Meteorological Parameters in Predicting Rainfall Events,\" IEEE Access, vol. 13, pp. 111529-111541, 2025.",
    "S. Manandhar, S. Dev, Y. H. Lee, Y. S. Meng and S. Winkler, \"A data-driven approach for accurate rainfall prediction,\" IEEE Trans. Geosci. Remote Sens., vol. 57, no. 11, 2019.",
    "R. E. N. Macabiog and J. C. Dela Cruz, \"Rainfall predictive approach for La Trinidad, Benguet using machine learning classification,\" Proc. IEEE HNICEM, 2019.",
    "I. Gad and D. Hosahalli, \"A comparative study of prediction and classification models on NCDC weather data,\" Int. J. Comput. Appl., vol. 44, no. 5, 2022.",
    "T. Chen and C. Guestrin, \"XGBoost: A Scalable Tree Boosting System,\" Proc. 22nd ACM SIGKDD, pp. 785-794, 2016.",
    "S. M. Lundberg and S.-I. Lee, \"A Unified Approach to Interpreting Model Predictions,\" Proc. NeurIPS, 2017.",
    "H. Hersbach et al., \"The ERA5 global reanalysis,\" Q. J. R. Meteorol. Soc., vol. 146, pp. 1999-2049, 2020.",
    "American Meteorological Society, \"Rain,\" Glossary of Meteorology. https://glossary.ametsoc.org/wiki/Rain",
  ].map((t, i, a) => ({ text: t, options: { bullet: { type: "number" }, breakLine: i < a.length - 1, paraSpaceAfter: 6 } })),
  { x: 0.6, y: 1.4, w: 12.1, h: 5.4, fontSize: 14 });
}

// ============================================================ 33 Thank you
{
  const s = pres.addSlide({ masterName: "DARK" });
  T(s, "Thank You", { x: 0.7, y: 2.4, w: 12, h: 1.3, fontFace: HEAD, fontSize: 60, bold: true, color: C.white });
  T(s, "Questions & Suggestions", { x: 0.7, y: 3.7, w: 12, h: 0.6, fontSize: 24, color: C.amber, italic: true });
}

pres.writeFile({ fileName: path.join(ROOT, "docs", "Final_Review_Rainfall_Intensity_Prediction.pptx") })
  .then((f) => console.log("Saved", f));
