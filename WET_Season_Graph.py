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

# Fill Model column for Wet season (it has NaN but should have the model type)
df['Model'] = df['Model'].ffill()

# Extract WET season data only
wet_data = df[(df['Season'] == 'Wet')].copy()

# Pivot to get OLS and GWR in separate columns
wet_pivot = wet_data.pivot_table(
    index='Year', 
    columns='Model', 
    values='R²',
    aggfunc='first'
)

# Extract arrays
years = wet_pivot.index.astype(int).values
ols_rsquared = wet_pivot['OLS'].values
gwr_rsquared = wet_pivot['GWR'].values

# ============================================================
# CREATE FIGURE AND AXIS
# ============================================================
fig, ax = plt.subplots(figsize=(14, 7))

# ============================================================
# PLOT BOTH LINES
# ============================================================
# OLS R² line
ax.plot(years, ols_rsquared, 
        marker='o', 
        linewidth=2.5, 
        markersize=7, 
        color='#D85A30',  # Coral/orange color
        label='OLS R²',
        linestyle='-',
        zorder=3)

# GWR R² line
ax.plot(years, gwr_rsquared, 
        marker='s', 
        linewidth=2.5, 
        markersize=7, 
        color='#185FA5',  # Blue color
        label='GWR R²',
        linestyle='-',
        zorder=3)

# ============================================================
# FORMAT AXES
# ============================================================
# Set font to Times New Roman for all text
plt.rcParams['font.family'] = 'Times New Roman'

# X-axis
ax.set_xlabel('Year', fontsize=15, fontweight='bold')
ax.set_xticks(years[::2])  # Show every 2 years to avoid crowding
ax.set_xticklabels(years[::2], fontsize=12)
ax.set_xlim(years[0] - 1, years[-1] + 1)

# Y-axis
ax.set_ylabel('R² Value', fontsize=15, fontweight='bold')
ax.set_ylim(0, 1.0)
ax.set_yticks(np.arange(0, 1.1, 0.1))
ax.set_yticklabels([f'{i:.1f}' for i in np.arange(0, 1.1, 0.1)], fontsize=12)

# ============================================================
# GRID
# ============================================================
ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.7, zorder=1)
ax.set_axisbelow(True)

# ============================================================
# LEGEND
# ============================================================
ax.legend(fontsize=13, 
          loc='lower right', 
          framealpha=0.95,
          edgecolor='black',
          fancybox=True,
          shadow=True)

# ============================================================
# SPINES & LAYOUT
# ============================================================
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_linewidth(1.2)
ax.spines['bottom'].set_linewidth(1.2)

# ============================================================
# ADD TEXT BOX WITH STATISTICS
# ============================================================
avg_ols = np.mean(ols_rsquared)
avg_gwr = np.mean(gwr_rsquared)
improvement = ((avg_gwr - avg_ols) / avg_ols) * 100

stats_text = f'Avg OLS R²: {avg_ols:.3f}\nAvg GWR R²: {avg_gwr:.3f}\nImprovement: {improvement:.1f}%'
ax.text(0.02, 0.98, stats_text, 
        transform=ax.transAxes,
        fontsize=11,
        verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5),
        family='Times New Roman')

plt.tight_layout()

# ============================================================
# SAVE & SHOW
# ============================================================
plt.savefig('WET_Season_OLS_vs_GWR_Rsquared_Trend.png', dpi=300, bbox_inches='tight')
print("✓ WET Season graph saved as 'WET_Season_OLS_vs_GWR_Rsquared_Trend.png'")
print(f"\nData Summary (WET Season):")
print(f"  Years analyzed: {years[0]} - {years[-1]} ({len(years)} years)")
print(f"  Average OLS R²: {avg_ols:.4f}")
print(f"  Average GWR R²: {avg_gwr:.4f}")
print(f"  Improvement: {improvement:.2f}%")
print(f"  Min OLS R²: {np.min(ols_rsquared):.4f}")
print(f"  Max OLS R²: {np.max(ols_rsquared):.4f}")
print(f"  Min GWR R²: {np.min(gwr_rsquared):.4f}")
print(f"  Max GWR R²: {np.max(gwr_rsquared):.4f}")

plt.show()
