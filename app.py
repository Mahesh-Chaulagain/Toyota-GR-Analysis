import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# PAGE SETUP
# ============================================================
st.set_page_config(
    page_title="Toyota GR Cup Analysis",
    layout="wide",
    page_icon="🏎️"
)

# Simple Toyota GR Styling
st.markdown("""
<style>
    .main-title {
        background: linear-gradient(135deg, #EB0A1E 0%, #000000 100%);
        color: white;
        padding: 2rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 2rem;
    }
    .toyota-red { color: #EB0A1E; font-weight: bold; }
    .metric-box {
        background: linear-gradient(135deg, #EB0A1E 0%, #C4161C 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def read_csv_file(file):
    """Read CSV with semicolon or comma separator"""
    try:
        return pd.read_csv(file, sep=";")
    except:
        file.seek(0)
        try:
            return pd.read_csv(file, sep=",")
        except:
            return None

def convert_time_to_seconds(time_str):
    """Convert time format to seconds"""
    if pd.isna(time_str):
        return np.nan
    time_str = str(time_str).strip().lstrip("+")
    try:
        if ":" in time_str:
            parts = time_str.split(":")
            if len(parts) == 2:
                return float(parts[0]) * 60 + float(parts[1])
            elif len(parts) == 3:
                return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
        return float(time_str)
    except:
        return np.nan

def prepare_race_data(df):
    """Clean and prepare race data"""
    df = df.copy()
    df.columns = df.columns.str.strip()
    
    if "NUMBER" in df.columns:
        df["NUMBER"] = df["NUMBER"].astype(str).str.replace(r"\.0$", "", regex=True)
    if "FL_TIME" in df.columns:
        df["FL_SECONDS"] = df["FL_TIME"].apply(convert_time_to_seconds)
    if "GAP_FIRST" in df.columns:
        df["GAP_SECONDS"] = df["GAP_FIRST"].apply(convert_time_to_seconds)
    if "POSITION" in df.columns:
        df["POSITION"] = pd.to_numeric(df["POSITION"], errors="coerce")
    
    return df

def get_podium_color(position):
    """Return color for positions"""
    colors = {1: "#FFD700", 2: "#C0C0C0", 3: "#CD7F32"}
    return colors.get(position, "#1E88E5")

# ============================================================
# HEADER
# ============================================================
st.markdown("""
<div class="main-title">
    <h1>🏎️ Toyota GR Cup Race Analysis</h1>
    <p style="font-size: 1.2rem; margin-top: 0.5rem;">Hack the Track - Performance Analytics Dashboard</p>
</div>
""", unsafe_allow_html=True)


# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.header("📁 Upload Files")
    uploaded_files = st.file_uploader(
        "Choose CSV files",
        type=["csv"],
        accept_multiple_files=True
    )
    
    st.write("Filename as : 03_Provisional Results_Race 1_Anonymized.csv")
    st.markdown(":rainbow[Upload two similar files for comparison]")
    st.markdown("---")
    st.subheader("Settings")
    show_explanations = st.checkbox("Show Explanations", value=True)
    chart_height = st.slider("Chart Height", 300, 600, 400, 50)

# ============================================================
# MAIN APP
# ============================================================

if not uploaded_files:
    st.info("👆 Upload race CSV files from the sidebar to begin analysis")
    
    st.subheader("Expected CSV Format")
    example_df = pd.DataFrame({
        'POSITION': [1, 2, 3],
        'NUMBER': [5, 12, 8],
        'FL_TIME': ['1:23.456', '1:23.789', '1:24.012'],
        'FL_KPH': [185.5, 184.2, 183.8],
        'GAP_FIRST': ['-', '+0.333', '+0.556']
    })
    st.dataframe(example_df)
    st.stop()

# Load data
race_data = {}
for file in uploaded_files:
    df = read_csv_file(file)
    if df is not None:
        race_data[file.name] = prepare_race_data(df)
    else:
        st.error(f"Could not read: {file.name}")

if not race_data:
    st.error("No valid files loaded")
    st.stop()

race_names = list(race_data.keys())
all_drivers = sorted(set().union(*[set(df["NUMBER"].unique()) for df in race_data.values()]))

st.success(f"✅ Loaded {len(race_names)} race(s)")

# ============================================================
# TABS
# ============================================================
tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Race Results", "Driver Analysis", "Statistics"])

# ============================================================
# TAB 1: OVERVIEW
# ============================================================
with tab1:
    st.header("Quick Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Races", len(race_data))
    col2.metric("Drivers", len(all_drivers))
    col3.metric("Entries", sum(len(df) for df in race_data.values()))
    col4.metric("Avg Best Lap", f"{np.mean([df['FL_SECONDS'].min() for df in race_data.values()]):.2f}s")
    
    st.markdown("---")
    
    for race_name, df in race_data.items():
        st.subheader(race_name)
        
        winner = df.loc[df["POSITION"] == 1, "NUMBER"].values[0] if 1 in df["POSITION"].values else "N/A"
        fastest_idx = df["FL_SECONDS"].idxmin()
        fastest_driver = df.loc[fastest_idx, "NUMBER"]
        fastest_time = df.loc[fastest_idx, "FL_TIME"]
        
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("Winner", f"#{winner}")
        col2.metric("Fastest Lap", f"#{fastest_driver}")
        col3.metric("Best Time", fastest_time)
        col4.metric("Drivers", len(df))
        col5.metric("Avg Gap", f"{df['GAP_SECONDS'].mean():.2f}s")
        
        st.markdown("---")
    
    if show_explanations:
        st.info("""
        **Summary:** This overview shows key metrics for each race including the winner, 
        fastest lap holder, and average gaps between drivers.
        """)

# ============================================================
# TAB 2: RACE RESULTS
# ============================================================
with tab2:
    st.header("Race Results")
    
    selected_race = st.selectbox("Select Race", race_names)
    df = race_data[selected_race]
    
    # Podium
    st.subheader("🏆 Podium")
    podium = df.nsmallest(3, "POSITION")
    
    col1, col2, col3 = st.columns(3)
    for idx, col in enumerate([col1, col2, col3]):
        if idx < len(podium):
            p = podium.iloc[idx]
            with col:
                st.metric(f"{['🥇 1st', '🥈 2nd', '🥉 3rd'][idx]}", f"Car #{p['NUMBER']}")
                st.write(f"Time: {p['FL_TIME']}")
    
    if show_explanations:
        st.info("**Podium:** Top 3 finishers in the race. 1st = Gold, 2nd = Silver, 3rd = Bronze")
    
    st.markdown("---")
    
    # Finishing positions
    st.subheader("📊 Finishing Positions")
    
    df_sorted = df.sort_values("POSITION")
    fig_pos = go.Figure()
    
    for _, row in df_sorted.iterrows():
        fig_pos.add_trace(go.Bar(
            x=[row["POSITION"]],
            y=[f"Car #{row['NUMBER']}"],
            orientation='h',
            marker_color=get_podium_color(row["POSITION"]),
            text=f"P{int(row['POSITION'])}",
            textposition='inside',
            hovertemplate=f"Car #{row['NUMBER']}<br>Position: {int(row['POSITION'])}<br>Time: {row['FL_TIME']}<extra></extra>",
            showlegend=False
        ))
    
    fig_pos.update_layout(
        xaxis_title="Position",
        yaxis_title="Driver",
        height=max(400, len(df) * 25),
        yaxis=dict(autorange="reversed")
    )
    st.plotly_chart(fig_pos, use_container_width=True)
    
    if show_explanations:
        winner = df_sorted.iloc[0]["NUMBER"]
        st.info(f"""
        **Chart Explanation:** Shows where each driver finished. Gold/Silver/Bronze = Podium positions.
        Car #{winner} won this race.
        """)
    
    st.markdown("---")
    
    # Lap times
    st.subheader("⏱️ Lap Times Comparison")
    
    df_lap = df.sort_values("FL_SECONDS")
    fig_lap = px.bar(
        df_lap,
        x="NUMBER",
        y="FL_SECONDS",
        color="FL_SECONDS",
        color_continuous_scale=["green", "yellow", "red"],
        text="FL_TIME",
        labels={"FL_SECONDS": "Time (s)", "NUMBER": "Car"}
    )
    fig_lap.update_traces(textposition='outside')
    fig_lap.update_yaxes(range=[90, 100])
    fig_lap.update_layout(height=chart_height, showlegend=False)
    st.plotly_chart(fig_lap, use_container_width=True)
    
    if show_explanations:
        fastest = df_lap.iloc[0]
        slowest = df_lap.iloc[-1]
        diff = slowest["FL_SECONDS"] - fastest["FL_SECONDS"]
        st.info(f"""
        **Chart Explanation:** Lower bars = faster lap times. 
        Fastest: Car #{fastest['NUMBER']} ({fastest['FL_TIME']}) | 
        Slowest: Car #{slowest['NUMBER']} ({slowest['FL_TIME']}) | 
        Difference: {diff:.3f}s
        """)
    
    st.markdown("---")
    
    # Full results table
    st.subheader("📋 Full Results")
    display_df = df[["POSITION", "NUMBER", "FL_TIME", "FL_KPH", "GAP_FIRST"]].sort_values("POSITION")
    display_df.columns = ["Position", "Car", "Best Lap", "Speed (KPH)", "Gap"]
    st.dataframe(display_df, use_container_width=True, height=400)
    
    if show_explanations:
        st.info("""
        **Table Columns:** Position = finish order | Car = car number | Best Lap = fastest lap time | 
        Speed = top speed during best lap | Gap = time behind winner
        """)
    
    st.markdown("---")
    
    # Gap analysis
    st.subheader("⏳ Gap to Winner")
    fig_gap = px.bar(
        df.sort_values("POSITION"),
        x="NUMBER",
        y="GAP_SECONDS",
        color="GAP_SECONDS",
        color_continuous_scale="Reds",
        labels={"GAP_SECONDS": "Gap (s)", "NUMBER": "Car"}
    )
    fig_gap.update_layout(height=chart_height, showlegend=False)
    st.plotly_chart(fig_gap, use_container_width=True)
    
    if show_explanations:
        st.info("**Chart Explanation:** Shows how far behind each driver was from the winner. No bar = winner.")

# ============================================================
# TAB 3: DRIVER ANALYSIS
# ============================================================
with tab3:
    st.header("Individual Driver Analysis")
    
    selected_driver = st.selectbox("Select Driver", all_drivers)
    
    # Collect driver data
    driver_results = []
    for race_name, df in race_data.items():
        driver_row = df[df["NUMBER"] == selected_driver]
        if not driver_row.empty:
            row = driver_row.iloc[0]
            driver_results.append({
                "Race": race_name,
                "Position": int(row["POSITION"]),
                "Lap Time": row["FL_TIME"],
                "Seconds": row["FL_SECONDS"],
                "Gap": row["GAP_FIRST"]
            })
    
    if driver_results:
        results_df = pd.DataFrame(driver_results)
        
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Races", len(driver_results))
        col2.metric("Best Finish", f"P{results_df['Position'].min()}")
        col3.metric("Avg Position", f"P{results_df['Position'].mean():.1f}")
        col4.metric("Best Lap", f"{results_df['Seconds'].min():.3f}s")
        
        st.markdown("---")
        
        # Position trend
        st.subheader("📈 Position Trend")
        fig_pos = px.line(
            results_df,
            x="Race",
            y="Position",
            markers=True,
            labels={"Position": "Finish Position"}
        )
        fig_pos.update_layout(height=chart_height, yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig_pos, use_container_width=True)
        
        if show_explanations:
            st.info("**Chart Explanation:** Shows finishing position across races. Lower is better. Downward trend = improving.")
        
        st.markdown("---")
        
        # Lap time trend
        st.subheader("⏱️ Lap Time Trend")
        fig_lap = px.bar(
            results_df,
            x="Race",
            y="Seconds",
            color="Seconds",
            color_continuous_scale=["green", "yellow", "red"],
            text="Lap Time",
            labels={"Seconds": "Time (s)"}
        )
        fig_lap.update_traces(textposition='outside')
        fig_lap.update_layout(height=chart_height, showlegend=False)
        st.plotly_chart(fig_lap, use_container_width=True)
        
        if show_explanations:
            best_race = results_df.loc[results_df["Seconds"].idxmin(), "Race"]
            best_time = results_df.loc[results_df["Seconds"].idxmin(), "Lap Time"]
            st.info(f"**Chart Explanation:** Best performance was in {best_race} with {best_time}")
        
        st.markdown("---")
        
        # Results table
        st.subheader("📋 All Results")
        st.dataframe(results_df, use_container_width=True)
        
    else:
        st.warning(f"No data for Car #{selected_driver}")

# ============================================================
# TAB 4: STATISTICS
# ============================================================
with tab4:
    st.header("Statistics & Comparison")
    
    # Multi-race comparison
    if len(race_data) >= 2:
        st.subheader("🔄 Driver Comparison")
        
        selected_drivers = st.multiselect(
            "Select drivers to compare",
            all_drivers,
            default=all_drivers[:min(3, len(all_drivers))]
        )
        
        if len(selected_drivers) >= 2:
            comparison_data = []
            for race_name, df in race_data.items():
                for driver in selected_drivers:
                    driver_row = df[df["NUMBER"] == driver]
                    if not driver_row.empty:
                        comparison_data.append({
                            "Race": race_name,
                            "Driver": f"Car #{driver}",
                            "Position": driver_row.iloc[0]["POSITION"],
                            "Lap Time": driver_row.iloc[0]["FL_SECONDS"]
                        })
            
            comp_df = pd.DataFrame(comparison_data)
            
            # Position comparison
            fig_comp_pos = px.bar(
                comp_df,
                x="Race",
                y="Position",
                color="Driver",
                barmode="group",
                title="Position Comparison"
            )
            fig_comp_pos.update_layout(height=chart_height, yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig_comp_pos, use_container_width=True)
            
            if show_explanations:
                st.info("**Chart Explanation:** Compare finishing positions. Lower bars = better performance.")
            
            st.markdown("---")
            
            # Lap time comparison
            fig_comp_lap = px.line(
                comp_df,
                x="Race",
                y="Lap Time",
                color="Driver",
                markers=True,
                title="Lap Time Comparison"
            )
            fig_comp_lap.update_layout(height=chart_height)
            st.plotly_chart(fig_comp_lap, use_container_width=True)
            
            if show_explanations:
                st.info("**Chart Explanation:** Compare lap times across races. Lower = faster.")
        
        else:
            st.info("Select at least 2 drivers to compare")
    
    st.markdown("---")
    
    # Race statistics
    st.subheader("📊 Race Statistics")
    
    stat_race = st.selectbox("Select race for stats", race_names, key="stat_race")
    df_stat = race_data[stat_race]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Lap Time Stats**")
        stats = pd.DataFrame({
            "Metric": ["Fastest", "Slowest", "Average", "Median", "Range"],
            "Value (s)": [
                f"{df_stat['FL_SECONDS'].min():.3f}",
                f"{df_stat['FL_SECONDS'].max():.3f}",
                f"{df_stat['FL_SECONDS'].mean():.3f}",
                f"{df_stat['FL_SECONDS'].median():.3f}",
                f"{df_stat['FL_SECONDS'].max() - df_stat['FL_SECONDS'].min():.3f}"
            ]
        })
        st.dataframe(stats, use_container_width=True)
    
    with col2:
        fig_box = px.box(
            df_stat,
            y="FL_SECONDS",
            title="Lap Time Distribution"
        )
        fig_box.update_layout(height=300, showlegend=False)
        st.plotly_chart(fig_box, use_container_width=True)
    
    if show_explanations:
        st.info("""
        **Statistics Explanation:** 
        - Fastest/Slowest = best and worst lap times
        - Average = sum of all times ÷ number of drivers
        - Median = middle value
        - Range = difference between fastest and slowest
        - Box plot shows data distribution (box = middle 50% of times)
        """)
    
    st.markdown("---")
    
    # Winners summary
    if len(race_data) > 1:
        st.subheader("🏆 Winners Summary")
        
        winners = []
        for race_name, df in race_data.items():
            winner = df.loc[df["POSITION"] == 1]
            if not winner.empty:
                winners.append({
                    "Race": race_name,
                    "Winner": f"Car #{winner.iloc[0]['NUMBER']}",
                    "Time": winner.iloc[0]['FL_TIME']
                })
        
        winners_df = pd.DataFrame(winners)
        st.dataframe(winners_df, use_container_width=True)
        
        # Win counts
        win_counts = winners_df["Winner"].value_counts().reset_index()
        win_counts.columns = ["Driver", "Wins"]
        
        fig_wins = px.pie(win_counts, values="Wins", names="Driver", title="Win Distribution")
        fig_wins.update_layout(height=400)
        st.plotly_chart(fig_wins, use_container_width=True)
        
        if show_explanations:
            most_wins = win_counts.iloc[0]
            st.info(f"**Summary:** {most_wins['Driver']} has the most wins with {most_wins['Wins']} race(s)")

# ============================================================
# DOWNLOAD SECTION
# ============================================================
st.markdown("---")
st.header("💾 Download Data")

col1, col2 = st.columns(2)

with col1:
    # Summary report
    report = f"GR CUP ANALYSIS REPORT\n{'='*50}\n\n"
    for race_name, df in race_data.items():
        winner = df.loc[df["POSITION"] == 1, "NUMBER"].values[0] if 1 in df["POSITION"].values else "N/A"
        fastest_idx = df["FL_SECONDS"].idxmin()
        fastest_driver = df.loc[fastest_idx, "NUMBER"]
        fastest_time = df.loc[fastest_idx, "FL_TIME"]
        
        report += f"RACE: {race_name}\n"
        report += f"Winner: Car #{winner}\n"
        report += f"Fastest Lap: Car #{fastest_driver} ({fastest_time})\n"
        report += f"Drivers: {len(df)}\n\n"
    
    st.download_button(
        "📄 Download Text Report",
        report,
        "race_report.txt",
        "text/plain"
    )

with col2:
    # Combined CSV
    combined = []
    for race_name, df in race_data.items():
        df_copy = df.copy()
        df_copy["Race"] = race_name
        combined.append(df_copy)
    combined_df = pd.concat(combined, ignore_index=True)
    
    st.download_button(
        "📊 Download CSV Data",
        combined_df.to_csv(index=False),
        "all_races.csv",
        "text/csv"
    )

st.markdown("---")
st.caption("🏁 GR Cup Race Analysis Dashboard")