import os
import sys
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("whitegrid")

# --- 1. Load Data ---
base_dir = os.path.dirname(__file__)
file_path = os.path.join(base_dir, 'biometric_sorted.csv')  # ensure path is relative to this script

try:
    df = pd.read_csv(file_path)
except FileNotFoundError:
    print(f"File not found: {file_path}")
    sys.exit(1)

# Validate required columns
required_cols = {'date', 'bio_age_5_17', 'bio_age_17_', 'state'}
missing = required_cols - set(df.columns)
if missing:
    print(f"Missing required columns in CSV: {missing}")
    sys.exit(1)

# Ensure date is in datetime format (CSV saves it as string)
df['date'] = pd.to_datetime(df['date'], errors='coerce')
df = df.dropna(subset=['date']).copy()

# Ensure numeric columns and fill NaNs
df['bio_age_5_17'] = pd.to_numeric(df['bio_age_5_17'], errors='coerce').fillna(0).astype(int)
df['bio_age_17_'] = pd.to_numeric(df['bio_age_17_'], errors='coerce').fillna(0).astype(int)

# Create a 'Total' column for easier analysis
df['total_registrations'] = df['bio_age_5_17'] + df['bio_age_17_']

# --- 2. Separate Data Phases ---
cutoff_date = pd.Timestamp('2025-08-01')
df_monthly = df[df['date'] < cutoff_date].copy()
df_daily = df[df['date'] >= cutoff_date].copy()

# --- 3. Analysis: Trend Visualization ---
daily_sums = df_daily.groupby('date')['total_registrations'].sum().sort_index()

if daily_sums.empty:
    print("No daily data found for Phase 2 (dates >= 2025-08-01). Skipping trend plot.")
else:
    plt.figure(figsize=(14, 8))
    plt.plot(daily_sums.index, daily_sums.values, label='Daily Registrations (Phase 2)', color='teal', alpha=0.6)

    # Add Moving Average to show the "Real" Trend line
    daily_trend = daily_sums.rolling(window=7, min_periods=1).mean()
    plt.plot(daily_trend.index, daily_trend.values, label='7-Day Moving Average', color='orange', linewidth=2.5)

    plt.title('Operational Trend: Daily Biometric Registrations (Phase 2)', fontsize=14)
    plt.xlabel('Date')
    plt.ylabel('Registrations')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    out_path = os.path.join(base_dir, 'trend_analysis.png')
    plt.savefig(out_path)
    plt.close()
    print(f"Analysis 1: Trend chart saved as '{out_path}'")

# --- 4. Analysis: Operational Patterns (Day of Week) ---
if not df_daily.empty:
    df_daily.loc[:, 'day_of_week'] = df_daily['date'].dt.day_name()
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    avg_daily_performance = df_daily.groupby('day_of_week')['total_registrations'].mean().reindex(day_order).fillna(0)
    print("\n--- Insight: Day of Week Performance ---")
    print(avg_daily_performance.round(1))
else:
    print("\nNo Phase 2 daily data to compute day-of-week performance.")

# --- 5. Analysis: Anomaly Detection ---
if not daily_sums.empty:
    mean_val = daily_sums.mean()
    std_val = daily_sums.std(ddof=0)
    low_activity_threshold = mean_val - (1.5 * std_val)
    anomalies = daily_sums[daily_sums < low_activity_threshold]
    print("\n--- Insight: Anomalies Detected (Potential Issues/Holidays) ---")
    print(f"Threshold for Low Activity: < {int(low_activity_threshold)} registrations")
    if anomalies.empty:
        print("No anomalous low-activity dates detected.")
    else:
        print("Dates with anomalous low activity:")
        print(anomalies)
else:
    print("\nNo daily sums available for anomaly detection.")

# --- 6. Analysis: Demographic Indicators ---
state_stats = df.groupby('state')[['bio_age_5_17', 'bio_age_17_']].sum()
denom = state_stats['bio_age_5_17'] + state_stats['bio_age_17_']
state_stats['child_ratio'] = state_stats['bio_age_5_17'].divide(denom).fillna(0)
state_stats = state_stats.sort_values('child_ratio', ascending=False)

print("\n--- Insight: Predictive Demographic Indicators ---")
print("States driven by Child Enrolment (Top 5 Highest Child Ratio):")
print(state_stats['child_ratio'].head(5))
print("\nStates driven by Adult Updates (Top 5 Lowest Child Ratio):")
print(state_stats['child_ratio'].tail(5))