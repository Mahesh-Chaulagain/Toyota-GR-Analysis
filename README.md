# 🏎️ Toyota GR Cup Race Analysis Dashboard

An interactive Streamlit dashboard built for **Hack the Track – Toyota GR Cup**, designed to analyze race performance, compare drivers, visualize lap times, and generate summary reports from multiple CSV race files.

This tool automatically reads various race result formats, cleans the data, processes lap times, and builds detailed visual analytics using **Plotly**, **Pandas**, and **NumPy**.

---

## 📌 Features

### ✔️ **Dashboard Overview**
- Number of races, drivers, entries, average fastest laps
- Per-race winners, fastest drivers, and average gaps
- Summary explanations for easier interpretation

### ✔️ **Race Results Analysis**
- Podium visualization (Gold / Silver / Bronze)
- Finishing positions chart
- Lap time comparison (bar chart with color scale)
- Gap-to-winner visualization
- Detailed results table

### ✔️ **Driver Performance Analysis**
- Driver-specific metrics across races
- Position trend line chart
- Lap time trend bar chart
- Individual result table

### ✔️ **Statistical Insights**
- Lap time box plot & descriptive statistics
- Multi-driver comparison charts
- Win distribution analysis (pie chart)

### ✔️ **Downloads**
- Auto-generated text summary report
- Combined CSV export of all loaded races

---

## 📁 Expected CSV Format

Uploaded race files should contain at least:

| POSITION | NUMBER | FL_TIME | FL_KPH | GAP_FIRST |
|---------|--------|---------|--------|-----------|

Example:
POSITION,NUMBER,FL_TIME,FL_KPH,GAP_FIRST
1,5,1:23.456,185.5,-
2,12,1:23.789,184.2,+0.333
3,8,1:24.012,183.8,+0.556


The app automatically detects:
- `;` or `,` separators  
- Time formats like `1:23.456`, `+0.345`, etc.

---

## 🚀 How to Run

### 1️⃣ Create Environment (optional but recommended)
python -m venv env
source env/bin/activate   # macOS/Linux
env\Scripts\activate      # Windows


### 2️⃣ Install Dependencies
pip install -r requirements.txt

### 3️⃣ Launch the App
streamlit run app.py

[Note: Rename your main script to app.py before running]