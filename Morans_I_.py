import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

print("====================================================")
print("   MORAN'S I TEMPORAL TREND VISUALIZATION")
print("====================================================")

# ============================================================
# READ EXCEL DATA
# ============================================================

excel_file = "graphs_data_for_MoransI.xlsx"

try:
    df = pd.read_excel(excel_file)
    print("✓ Excel loaded successfully")
except FileNotFoundError:
    print("ERROR: Excel file not found")
    print("Place Excel file in same folder")
    exit()

# ============================================================
# CHECK DATA STRUCTURE
# ============================================================

print("\nColumns available:")
print(df.columns.tolist())
print("\nFirst 10 rows:")
print(df.head(10))

# ============================================================
# CLEAN DATA - HANDLE NaN IN YEAR COLUMN
# ============================================================

# Forward fill Year column to handle NaN values (when Year only appears once per pair)
df['Year'] = df['Year'].fillna(method='ffill')

# Convert year to integer (now should work without NaN)
df['Year'] = df['Year'].astype(int)

# Standardize column names to match expected format
# Handle different possible column name formats
if "Moran's I" in df.columns:
    df.rename(columns={"Moran's I": "Morans_I"}, inplace=True)
elif "Morans I" in df.columns:
    pass  # Already correct
    
if "z score" in df.columns:
    df.rename(columns={"z score": "Z_score"}, inplace=True)
elif "Z score" in df.columns:
    df.rename(columns={"Z score": "Z_score"}, inplace=True)

print("\nData after cleaning:")
print(df.head(10))

# ============================================================
# SEPARATE DRY AND WET SEASONS
# ============================================================

dry_data = df[df['Season'] == 'Dry'].copy()
wet_data = df[df['Season'] == 'Wet'].copy()

# Reset indices for merging
dry_data = dry_data.reset_index(drop=True)
wet_data = wet_data.reset_index(drop=True)

# Extract unique years (sorted)
years = sorted(df['Year'].unique())

print(f"\nYears in dataset: {years[0]} - {years[-1]} ({len(years)} years)")
print(f"DRY season records: {len(dry_data)}")
print(f"WET season records: {len(wet_data)}")

# ============================================================
# FONT SETTINGS
# ============================================================

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 13

# ============================================================
# GRAPH 1: MORAN'S I TREND
# ============================================================

print("\nCreating Moran's I graph...")

fig, ax = plt.subplots(figsize=(13, 8))

# Dry season
ax.plot(
    dry_data['Year'].values,
    dry_data['Morans_I'].values,
    marker='o',
    markersize=7,
    linewidth=2.5,
    color='#E74C3C',
    label='Dry Season',
    zorder=3
)

# Wet season
ax.plot(
    wet_data['Year'].values,
    wet_data['Morans_I'].values,
    marker='s',
    markersize=7,
    linewidth=2.5,
    color='#3498DB',
    label='Wet Season',
    zorder=3
)

# Axis labels
ax.set_xlabel(
    "Year",
    fontsize=15,
    fontweight='bold'
)

ax.set_ylabel(
    "Moran's I",
    fontsize=15,
    fontweight='bold'
)

# Year formatting
ax.set_xticks(years[::2])
ax.set_xticklabels([str(i) for i in years[::2]], fontsize=12)
ax.tick_params(axis='y', labelsize=12)

# Grid
ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.7)
ax.set_axisbelow(True)

# Remove top and right spines
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_linewidth(1.2)
ax.spines['bottom'].set_linewidth(1.2)

# ============================================================
# STATISTICS BOX - MOVED TO TOP RIGHT
# ============================================================

dry_mean = dry_data['Morans_I'].mean()
wet_mean = wet_data['Morans_I'].mean()

stats = (
    f"Average Moran's I\n"
    f"Dry: {dry_mean:.4f}\n"
    f"Wet: {wet_mean:.4f}"
)

ax.text(
    0.98,
    0.97,
    stats,
    transform=ax.transAxes,
    fontsize=11,
    verticalalignment='top',
    horizontalalignment='right',
    bbox=dict(
        boxstyle='round',
        facecolor='wheat',
        edgecolor='black',
        alpha=0.8
    )
)

# Legend - MOVED BELOW GRAPH
ax.legend(
    loc='upper center',
    bbox_to_anchor=(0.5, -0.12),
    ncol=2,
    fontsize=13,
    frameon=True,
    edgecolor='black'
)

plt.subplots_adjust(bottom=0.18)

plt.savefig(
    "Moran_I_Temporal_Trend.png",
    dpi=300,
    bbox_inches='tight'
)

plt.close()

print("✓ Moran's I graph saved as 'Moran_I_Temporal_Trend.png'")

# ============================================================
# GRAPH 2: Z-SCORE TREND
# ============================================================

print("Creating Z-score graph...")

fig, ax = plt.subplots(figsize=(13, 8))

# Dry
ax.plot(
    dry_data['Year'].values,
    dry_data['Z_score'].values,
    marker='o',
    markersize=7,
    linewidth=2.5,
    color='#E74C3C',
    label='Dry Season',
    zorder=3
)

# Wet
ax.plot(
    wet_data['Year'].values,
    wet_data['Z_score'].values,
    marker='s',
    markersize=7,
    linewidth=2.5,
    color='#3498DB',
    label='Wet Season',
    zorder=3
)

# Axis labels
ax.set_xlabel(
    "Year",
    fontsize=15,
    fontweight='bold'
)

ax.set_ylabel(
    "Z-score (Statistical Significance)",
    fontsize=15,
    fontweight='bold'
)

ax.set_xticks(years[::2])
ax.set_xticklabels([str(i) for i in years[::2]], fontsize=12)
ax.tick_params(axis='y', labelsize=12)

# Reference line at z=1.96 (p=0.05)
ax.axhline(y=1.96, color='red', linestyle='--', linewidth=1.5, alpha=0.7, label='p = 0.05 (Z=1.96)')
ax.axhline(y=-1.96, color='red', linestyle='--', linewidth=1.5, alpha=0.7)
ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8, alpha=0.5)

# Grid
ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.7)
ax.set_axisbelow(True)

# Axis style
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_linewidth(1.2)
ax.spines['bottom'].set_linewidth(1.2)

# Statistics - MOVED TO TOP RIGHT
dry_z = dry_data['Z_score'].mean()
wet_z = wet_data['Z_score'].mean()

stats_z = (
    f"Average Z-score\n"
    f"Dry: {dry_z:.2f}\n"
    f"Wet: {wet_z:.2f}"
)

ax.text(
    0.98,
    0.97,
    stats_z,
    transform=ax.transAxes,
    fontsize=11,
    verticalalignment='top',
    horizontalalignment='left',
    bbox=dict(
        boxstyle='round',
        facecolor='lightblue',
        edgecolor='black',
        alpha=0.8
    )
)

# Legend - MOVED BELOW GRAPH
ax.legend(
    loc='upper center',
    bbox_to_anchor=(0.5, -0.12),
    ncol=3,
    fontsize=12,
    frameon=True,
    edgecolor='black'
)

plt.subplots_adjust(bottom=0.18)

plt.savefig(
    "Moran_Zscore_Temporal_Trend.png",
    dpi=300,
    bbox_inches='tight'
)

plt.close()

print("✓ Z-score graph saved as 'Moran_Zscore_Temporal_Trend.png'")

# ============================================================
# SUMMARY STATISTICS & INTERPRETATION
# ============================================================

print("\n" + "="*60)
print("SUMMARY STATISTICS")
print("="*60)
print(f"Years analysed: {years[0]} - {years[-1]} ({len(years)} years)")
print(f"\nMORAN'S I STATISTICS:")
print(f"  Average Dry Season:  {dry_mean:.4f}")
print(f"  Average Wet Season:  {wet_mean:.4f}")
print(f"  Dry Range:           {dry_data['Morans_I'].min():.4f} to {dry_data['Morans_I'].max():.4f}")
print(f"  Wet Range:           {wet_data['Morans_I'].min():.4f} to {wet_data['Morans_I'].max():.4f}")

print(f"\nZ-SCORE STATISTICS:")
print(f"  Average Dry Season:  {dry_z:.2f}")
print(f"  Average Wet Season:  {wet_z:.2f}")
print(f"  Dry Range:           {dry_data['Z_score'].min():.2f} to {dry_data['Z_score'].max():.2f}")
print(f"  Wet Range:           {wet_data['Z_score'].min():.2f} to {wet_data['Z_score'].max():.2f}")

# Significance interpretation
print(f"\nSIGNIFICANCE INTERPRETATION:")
print(f"  Z-score > 1.96  or  Z-score < -1.96  = Significant (p < 0.05)")
print(f"  -1.96 < Z-score < 1.96              = Not significant (p > 0.05)")

dry_sig = (dry_data['Z_score'].abs() > 1.96).sum()
wet_sig = (wet_data['Z_score'].abs() > 1.96).sum()

print(f"\n  Significant years (Dry): {dry_sig}/{len(dry_data)} ({dry_sig/len(dry_data)*100:.1f}%)")
print(f"  Significant years (Wet): {wet_sig}/{len(wet_data)} ({wet_sig/len(wet_data)*100:.1f}%)")

print("\n✓ ALL GRAPHS CREATED SUCCESSFULLY")
print("="*60)

# ============================================================
# INTERPRETATION GUIDE
# ============================================================

print("\nINTERPRETATION GUIDE:")
print("-" * 60)
print("MORAN'S I:")
print("  Positive value  → Spatial clustering (similar areas cluster)")
print("  Negative value  → Spatial dispersion (different areas scattered)")
print("  Value near 0    → Random spatial pattern (no clustering)")
print("\nZ-SCORE:")
print("  High |Z|  → Strong evidence of spatial pattern (not random)")
print("  Low |Z|   → Weak evidence (could be random)")
print("  Z > 1.96  → Statistically significant clustering (p < 0.05)")
print("-" * 60)
