import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# ============================================================
# READ DATA FROM EXCEL FILE
# ============================================================
excel_file = 'Graphs_data_for_R_square.xlsx'
df = pd.read_excel(excel_file, sheet_name='Sheet1')

# Clean the data - fill Year forward
df['Year'] = df['Year'].ffill()

# Fill Model column
df['Model'] = df['Model'].ffill()

# Extract DRY and WET season data
dry_data = df[(df['Season'] == 'Dry')].copy()
wet_data = df[(df['Season'] == 'Wet')].copy()

# Pivot to get OLS and GWR in separate columns
dry_pivot = dry_data.pivot_table(
    index='Year', 
    columns='Model', 
    values='R²',
    aggfunc='first'
)

wet_pivot = wet_data.pivot_table(
    index='Year', 
    columns='Model', 
    values='R²',
    aggfunc='first'
)

# Extract arrays
years = dry_pivot.index.astype(int).values
dry_ols = dry_pivot['OLS'].values
dry_gwr = dry_pivot['GWR'].values
wet_ols = wet_pivot['OLS'].values
wet_gwr = wet_pivot['GWR'].values

# ============================================================
# CREATE FIGURE WITH TWO SUBPLOTS
# ============================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

# Set font to Times New Roman
plt.rcParams['font.family'] = 'Times New Roman'

# ============================================================
# SUBPLOT 1: DRY SEASON
# ============================================================
ax1.plot(years, dry_ols, 
        marker='o', 
        linewidth=2.5, 
        markersize=7, 
        color='#D85A30',
        label='OLS R²',
        linestyle='-',
        zorder=3)

ax1.plot(years, dry_gwr, 
        marker='s', 
        linewidth=2.5, 
        markersize=7, 
        color='#185FA5',
        label='GWR R²',
        linestyle='-',
        zorder=3)

# Format DRY subplot
ax1.set_xlabel('Year', fontsize=14, fontweight='bold')
ax1.set_ylabel('R² Value', fontsize=14, fontweight='bold')
ax1.set_xticks(years[::2])
ax1.set_xticklabels(years[::2], fontsize=11)
ax1.set_xlim(years[0] - 1, years[-1] + 1)
ax1.set_ylim(0, 1.0)
ax1.set_yticks(np.arange(0, 1.1, 0.1))
ax1.set_yticklabels([f'{i:.1f}' for i in np.arange(0, 1.1, 0.1)], fontsize=11)
ax1.grid(True, alpha=0.3, linestyle='--', linewidth=0.7, zorder=1)
ax1.set_axisbelow(True)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)
ax1.spines['left'].set_linewidth(1.2)
ax1.spines['bottom'].set_linewidth(1.2)

# Add title for DRY subplot
ax1.text(0.5, 1.05, 'DRY Season', 
         transform=ax1.transAxes,
         fontsize=14,
         fontweight='bold',
         ha='center',
         family='Times New Roman')

# Add statistics for DRY
avg_dry_ols = np.mean(dry_ols)
avg_dry_gwr = np.mean(dry_gwr)
improvement_dry = ((avg_dry_gwr - avg_dry_ols) / avg_dry_ols) * 100
stats_text_dry = f'Avg OLS: {avg_dry_ols:.3f}\nAvg GWR: {avg_dry_gwr:.3f}\nImprv: {improvement_dry:.1f}%'
ax1.text(0.02, 0.98, stats_text_dry, 
        transform=ax1.transAxes,
        fontsize=10,
        verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
        family='Times New Roman')

ax1.legend(fontsize=12, loc='lower right', framealpha=0.95, edgecolor='black', fancybox=True)

# ============================================================
# SUBPLOT 2: WET SEASON
# ============================================================
ax2.plot(years, wet_ols, 
        marker='o', 
        linewidth=2.5, 
        markersize=7, 
        color='#D85A30',
        label='OLS R²',
        linestyle='-',
        zorder=3)

ax2.plot(years, wet_gwr, 
        marker='s', 
        linewidth=2.5, 
        markersize=7, 
        color='#185FA5',
        label='GWR R²',
        linestyle='-',
        zorder=3)

# Format WET subplot
ax2.set_xlabel('Year', fontsize=14, fontweight='bold')
ax2.set_ylabel('R² Value', fontsize=14, fontweight='bold')
ax2.set_xticks(years[::2])
ax2.set_xticklabels(years[::2], fontsize=11)
ax2.set_xlim(years[0] - 1, years[-1] + 1)
ax2.set_ylim(0, 1.0)
ax2.set_yticks(np.arange(0, 1.1, 0.1))
ax2.set_yticklabels([f'{i:.1f}' for i in np.arange(0, 1.1, 0.1)], fontsize=11)
ax2.grid(True, alpha=0.3, linestyle='--', linewidth=0.7, zorder=1)
ax2.set_axisbelow(True)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)
ax2.spines['left'].set_linewidth(1.2)
ax2.spines['bottom'].set_linewidth(1.2)

# Add title for WET subplot
ax2.text(0.5, 1.05, 'WET Season', 
         transform=ax2.transAxes,
         fontsize=14,
         fontweight='bold',
         ha='center',
         family='Times New Roman')

# Add statistics for WET
avg_wet_ols = np.mean(wet_ols)
avg_wet_gwr = np.mean(wet_gwr)
improvement_wet = ((avg_wet_gwr - avg_wet_ols) / avg_wet_ols) * 100
stats_text_wet = f'Avg OLS: {avg_wet_ols:.3f}\nAvg GWR: {avg_wet_gwr:.3f}\nImprv: {improvement_wet:.1f}%'
ax2.text(0.02, 0.98, stats_text_wet, 
        transform=ax2.transAxes,
        fontsize=10,
        verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5),
        family='Times New Roman')

ax2.legend(fontsize=12, loc='lower right', framealpha=0.95, edgecolor='black', fancybox=True)

plt.tight_layout()

# ============================================================
# SAVE & SHOW
# ============================================================
plt.savefig('Combined_Seasons_OLS_vs_GWR_Rsquared_Trend.png', dpi=300, bbox_inches='tight')
print("✓ Combined seasonal graph saved as 'Combined_Seasons_OLS_vs_GWR_Rsquared_Trend.png'")
print(f"\n{'='*70}")
print("DATA SUMMARY - DRY SEASON:")
print(f"{'='*70}")
print(f"  Years analyzed: {years[0]} - {years[-1]} ({len(years)} years)")
print(f"  Average OLS R²: {avg_dry_ols:.4f}")
print(f"  Average GWR R²: {avg_dry_gwr:.4f}")
print(f"  Improvement: {improvement_dry:.2f}%")
print(f"  Range OLS R²: {np.min(dry_ols):.4f} - {np.max(dry_ols):.4f}")
print(f"  Range GWR R²: {np.min(dry_gwr):.4f} - {np.max(dry_gwr):.4f}")

print(f"\n{'='*70}")
print("DATA SUMMARY - WET SEASON:")
print(f"{'='*70}")
print(f"  Years analyzed: {years[0]} - {years[-1]} ({len(years)} years)")
print(f"  Average OLS R²: {avg_wet_ols:.4f}")
print(f"  Average GWR R²: {avg_wet_gwr:.4f}")
print(f"  Improvement: {improvement_wet:.2f}%")
print(f"  Range OLS R²: {np.min(wet_ols):.4f} - {np.max(wet_ols):.4f}")
print(f"  Range GWR R²: {np.min(wet_gwr):.4f} - {np.max(wet_gwr):.4f}")

print(f"\n{'='*70}")
print("OVERALL COMPARISON:")
print(f"{'='*70}")
print(f"  Dry season has {abs(improvement_dry - improvement_wet):.1f}% difference in improvement vs Wet")
if improvement_dry > improvement_wet:
    print(f"  → DRY season shows MORE improvement with GWR")
else:
    print(f"  → WET season shows MORE improvement with GWR")

plt.show()
