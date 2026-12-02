import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

print("╔════════════════════════════════════════════════════════════════╗")
print("║     GWR IMPROVEMENT IN ADJUSTED R² - MASTER SCRIPT           ║")
print("║         Creating Trend Graph from Excel Data                 ║")
print("╚════════════════════════════════════════════════════════════════╝\n")

# ============================================================
# READ DATA FROM EXCEL FILE
# ============================================================

print("1. Reading Excel file...")

try:
    excel_file = 'Improvment_adjusted_R_square.xlsx'
    df = pd.read_excel(excel_file)

    print("   ✓ Excel file loaded successfully")

except FileNotFoundError:
    print("   ✗ ERROR: Excel file not found!")
    print("   Make sure 'Improvment_adjusted_R_square.xlsx' is in the same folder")
    exit()

# ============================================================
# CLEAN DATA
# ============================================================

df['Years'] = df['Years'].ffill()

dry = df[df['Season'] == 'Dry'].copy()
wet = df[df['Season'] == 'Wet'].copy()

years = dry['Years'].astype(int).values

dry_imp = dry['Improvement Adjusted R²'].values
wet_imp = wet['Improvement Adjusted R²'].values

# ============================================================
# CONVERT TO PERCENTAGES
# ============================================================

dry_imp = dry_imp * 100
wet_imp = wet_imp * 100

print(f"   ✓ {len(years)} years loaded")
print()

# ============================================================
# FONT
# ============================================================

plt.rcParams['font.family'] = 'Times New Roman'

# ============================================================
# CREATE GRAPH
# ============================================================

fig, ax = plt.subplots(figsize=(14,7))

ax.plot(
    years,
    dry_imp,
    marker='o',
    linewidth=2.5,
    markersize=7,
    color='#D85A30',
    label='Dry Season',
    linestyle='-',
    zorder=3
)

ax.plot(
    years,
    wet_imp,
    marker='s',
    linewidth=2.5,
    markersize=7,
    color='#185FA5',
    label='Wet Season',
    linestyle='-',
    zorder=3
)

# ============================================================
# AXES
# ============================================================

ax.set_xlabel(
    'Year',
    fontsize=15,
    fontweight='bold'
)

ax.set_ylabel(
    'Improvement in Adjusted R² (%)',
    fontsize=15,
    fontweight='bold'
)

ax.set_xticks(years[::2])
ax.set_xticklabels(years[::2], fontsize=12)

ax.tick_params(axis='y', labelsize=12)

ax.set_xlim(years[0]-1, years[-1]+1)

# Nice Y-axis spacing
ymin = np.floor(min(dry_imp.min(), wet_imp.min())/5)*5
ymax = np.ceil(max(dry_imp.max(), wet_imp.max())/5)*5

ax.set_ylim(ymin-2, ymax+2)

ax.set_yticks(np.arange(ymin, ymax+5, 5))

# ============================================================
# REMOVE GRID
# ============================================================

ax.grid(False)

# ============================================================
# SHOW ONLY LEFT & BOTTOM AXES
# ============================================================

ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

ax.spines['left'].set_linewidth(1.2)
ax.spines['bottom'].set_linewidth(1.2)

# ============================================================
# STATISTICS
# ============================================================

avg_dry = np.mean(dry_imp)
avg_wet = np.mean(wet_imp)

max_dry = np.max(dry_imp)
max_wet = np.max(wet_imp)

stats = (
    f'Average Dry: {avg_dry:.2f}%\n'
    f'Average Wet: {avg_wet:.2f}%\n'
    f'Max Dry: {max_dry:.2f}%\n'
    f'Max Wet: {max_wet:.2f}%'
)

ax.text(
    0.02,
    0.05,
    stats,
    transform=ax.transAxes,
    fontsize=11,
    verticalalignment='bottom',
    bbox=dict(
        boxstyle='round',
        facecolor='wheat',
        alpha=0.5
    ),
    family='Times New Roman'
)

# ============================================================
# LEGEND
# ============================================================

ax.legend(
    fontsize=13,
    loc='lower right',
    framealpha=0.95,
    edgecolor='black',
    fancybox=True,
    shadow=True
)

# ============================================================
# SAVE GRAPH
# ============================================================

plt.tight_layout()

plt.savefig(
    'Improvement_Adjusted_R2_Trend.png',
    dpi=300,
    bbox_inches='tight'
)

plt.show()

# ============================================================
# SUMMARY
# ============================================================

print("╔════════════════════════════════════════════════════╗")
print("║          SUMMARY OF IMPROVEMENT RESULTS           ║")
print("╚════════════════════════════════════════════════════╝")

print(f"\nYears analysed : {years[0]} - {years[-1]}")
print(f"Average Dry Improvement : {avg_dry:.2f}%")
print(f"Average Wet Improvement : {avg_wet:.2f}%")
print(f"Maximum Dry Improvement : {max_dry:.2f}%")
print(f"Maximum Wet Improvement : {max_wet:.2f}%")

if avg_dry > avg_wet:
    print("\n✓ Dry season shows greater average improvement.")
else:
    print("\n✓ Wet season shows greater average improvement.")

print("\nGraph saved as:")
print("Improvement_Adjusted_R2_Trend.png")