import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

print("╔════════════════════════════════════════════════════════════════╗")
print("║     OLS vs GWR R² VISUALIZATION - MASTER SCRIPT              ║")
print("║          Creating All Graphs from Excel Data                 ║")
print("╚════════════════════════════════════════════════════════════════╝\n")

# ============================================================
# READ DATA FROM EXCEL FILE
# ============================================================
print("1. Reading Excel file...")
try:
    excel_file = 'Graphs_data_for_R_square.xlsx'
    df = pd.read_excel(excel_file, sheet_name='Sheet1')
    print("   ✓ Excel file loaded successfully")
except FileNotFoundError:
    print("   ✗ ERROR: Excel file not found!")
    print("   Make sure 'Graphs_data_for_R_square.xlsx' is in the same folder as this script")
    exit()

# Clean the data - fill Year forward
df['Year'] = df['Year'].ffill()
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

print(f"   ✓ Data processed: {len(years)} years ({years[0]}-{years[-1]})")
print(f"   ✓ Seasons: DRY and WET")
print(f"   ✓ Models: OLS and GWR\n")

# Set font for all plots
plt.rcParams['font.family'] = 'Times New Roman'

# ============================================================
# GRAPH 1: DRY SEASON ONLY
# ============================================================
print("2. Creating DRY Season graph...")

fig1, ax1 = plt.subplots(figsize=(14, 7))

ax1.plot(years, dry_ols, 
        marker='o', linewidth=2.5, markersize=7, 
        color='#D85A30', label='OLS R²', linestyle='-', zorder=3)

ax1.plot(years, dry_gwr, 
        marker='s', linewidth=2.5, markersize=7, 
        color='#185FA5', label='GWR R²', linestyle='-', zorder=3)

ax1.set_xlabel('Year', fontsize=15, fontweight='bold')
ax1.set_ylabel('R² Value', fontsize=15, fontweight='bold')
ax1.set_xticks(years[::2])
ax1.set_xticklabels(years[::2], fontsize=12)
ax1.set_xlim(years[0] - 1, years[-1] + 1)
ax1.set_ylim(0, 1.0)
ax1.set_yticks(np.arange(0, 1.1, 0.1))
ax1.set_yticklabels([f'{i:.1f}' for i in np.arange(0, 1.1, 0.1)], fontsize=12)
ax1.grid(False, alpha=0.3, linestyle='--', linewidth=0.7, zorder=1)
ax1.set_axisbelow(True)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)
ax1.spines['left'].set_linewidth(1.2)
ax1.spines['bottom'].set_linewidth(1.2)

# Add statistics for DRY
avg_dry_ols = np.mean(dry_ols)
avg_dry_gwr = np.mean(dry_gwr)
improvement_dry = ((avg_dry_gwr - avg_dry_ols) / avg_dry_ols) * 100
stats_text_dry = f'Avg OLS R²: {avg_dry_ols:.3f}\nAvg GWR R²: {avg_dry_gwr:.3f}\nImprovement: {improvement_dry:.1f}%'
ax1.text(0.02, 0.98, stats_text_dry, 
        transform=ax1.transAxes, fontsize=11, verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
        family='Times New Roman')

ax1.legend(fontsize=13, loc='lower right', framealpha=0.95, edgecolor='black', fancybox=True, shadow=True)
plt.tight_layout()
plt.savefig('DRY_Season_OLS_vs_GWR_Rsquared_Trend.png', dpi=300, bbox_inches='tight')
print("   ✓ Saved: DRY_Season_OLS_vs_GWR_Rsquared_Trend.png")
plt.close()

# ============================================================
# GRAPH 2: WET SEASON ONLY
# ============================================================
print("3. Creating WET Season graph...")

fig2, ax2 = plt.subplots(figsize=(14, 7))

ax2.plot(years, wet_ols, 
        marker='o', linewidth=2.5, markersize=7, 
        color='#D85A30', label='OLS R²', linestyle='-', zorder=3)

ax2.plot(years, wet_gwr, 
        marker='s', linewidth=2.5, markersize=7, 
        color='#185FA5', label='GWR R²', linestyle='-', zorder=3)

ax2.set_xlabel('Year', fontsize=15, fontweight='bold')
ax2.set_ylabel('R² Value', fontsize=15, fontweight='bold')
ax2.set_xticks(years[::2])
ax2.set_xticklabels(years[::2], fontsize=12)
ax2.set_xlim(years[0] - 1, years[-1] + 1)
ax2.set_ylim(0, 1.0)
ax2.set_yticks(np.arange(0, 1.1, 0.1))
ax2.set_yticklabels([f'{i:.1f}' for i in np.arange(0, 1.1, 0.1)], fontsize=12)
ax2.grid(False, alpha=0.3, linestyle='--', linewidth=0.7, zorder=1)
ax2.set_axisbelow(True)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)
ax2.spines['left'].set_linewidth(1.2)
ax2.spines['bottom'].set_linewidth(1.2)

# Add statistics for WET
avg_wet_ols = np.mean(wet_ols)
avg_wet_gwr = np.mean(wet_gwr)
improvement_wet = ((avg_wet_gwr - avg_wet_ols) / avg_wet_ols) * 100
stats_text_wet = f'Avg OLS R²: {avg_wet_ols:.3f}\nAvg GWR R²: {avg_wet_gwr:.3f}\nImprovement: {improvement_wet:.1f}%'
ax2.text(0.02, 0.98, stats_text_wet, 
        transform=ax2.transAxes, fontsize=11, verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5),
        family='Times New Roman')

ax2.legend(fontsize=13, loc='lower right', framealpha=0.95, edgecolor='black', fancybox=True, shadow=True)
plt.tight_layout()
plt.savefig('WET_Season_OLS_vs_GWR_Rsquared_Trend.png', dpi=300, bbox_inches='tight')
print("   ✓ Saved: WET_Season_OLS_vs_GWR_Rsquared_Trend.png")
plt.close()

# ============================================================
# GRAPH 3: COMBINED (SIDE-BY-SIDE)
# ============================================================
print("4. Creating COMBINED Seasons graph...")

fig3, (ax3, ax4) = plt.subplots(1, 2, figsize=(16, 6))

# DRY subplot
ax3.plot(years, dry_ols, 
        marker='o', linewidth=2.5, markersize=7, 
        color='#D85A30', label='OLS R²', linestyle='-', zorder=3)

ax3.plot(years, dry_gwr, 
        marker='s', linewidth=2.5, markersize=7, 
        color='#185FA5', label='GWR R²', linestyle='-', zorder=3)

ax3.set_xlabel('Year', fontsize=14, fontweight='bold')
ax3.set_ylabel('R² Value', fontsize=14, fontweight='bold')
ax3.set_xticks(years[::2])
ax3.set_xticklabels(years[::2], fontsize=11)
ax3.set_xlim(years[0] - 1, years[-1] + 1)
ax3.set_ylim(0, 1.0)
ax3.set_yticks(np.arange(0, 1.1, 0.1))
ax3.set_yticklabels([f'{i:.1f}' for i in np.arange(0, 1.1, 0.1)], fontsize=11)
ax3.grid(False, alpha=0.3, linestyle='--', linewidth=0.7, zorder=1)
ax3.set_axisbelow(True)
ax3.spines['top'].set_visible(False)
ax3.spines['right'].set_visible(False)
ax3.spines['left'].set_linewidth(1.2)
ax3.spines['bottom'].set_linewidth(1.2)

ax3.text(0.5, 1.05, 'DRY Season', 
         transform=ax3.transAxes, fontsize=14, fontweight='bold', ha='center', family='Times New Roman')

ax3.text(0.02, 0.98, stats_text_dry, 
        transform=ax3.transAxes, fontsize=10, verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5), family='Times New Roman')

ax3.legend(fontsize=12, loc='lower right', framealpha=0.95, edgecolor='black', fancybox=True)

# WET subplot
ax4.plot(years, wet_ols, 
        marker='o', linewidth=2.5, markersize=7, 
        color='#D85A30', label='OLS R²', linestyle='-', zorder=3)

ax4.plot(years, wet_gwr, 
        marker='s', linewidth=2.5, markersize=7, 
        color='#185FA5', label='GWR R²', linestyle='-', zorder=3)

ax4.set_xlabel('Year', fontsize=14, fontweight='bold')
ax4.set_ylabel('R² Value', fontsize=14, fontweight='bold')
ax4.set_xticks(years[::2])
ax4.set_xticklabels(years[::2], fontsize=11)
ax4.set_xlim(years[0] - 1, years[-1] + 1)
ax4.set_ylim(0, 1.0)
ax4.set_yticks(np.arange(0, 1.1, 0.1))
ax4.set_yticklabels([f'{i:.1f}' for i in np.arange(0, 1.1, 0.1)], fontsize=11)
ax4.grid(True, alpha=0.3, linestyle='--', linewidth=0.7, zorder=1)
ax4.set_axisbelow(True)
ax4.spines['top'].set_visible(False)
ax4.spines['right'].set_visible(False)
ax4.spines['left'].set_linewidth(1.2)
ax4.spines['bottom'].set_linewidth(1.2)

ax4.text(0.5, 1.05, 'WET Season', 
         transform=ax4.transAxes, fontsize=14, fontweight='bold', ha='center', family='Times New Roman')

ax4.text(0.02, 0.98, stats_text_wet, 
        transform=ax4.transAxes, fontsize=10, verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5), family='Times New Roman')

ax4.legend(fontsize=12, loc='lower right', framealpha=0.95, edgecolor='black', fancybox=True)

plt.tight_layout()
plt.savefig('Combined_Seasons_OLS_vs_GWR_Rsquared_Trend.png', dpi=300, bbox_inches='tight')
print("   ✓ Saved: Combined_Seasons_OLS_vs_GWR_Rsquared_Trend.png")
plt.close()

# ============================================================
# PRINT SUMMARY STATISTICS
# ============================================================
print("\n" + "╔" + "═"*62 + "╗")
print("║" + " "*62 + "║")
print("║" + "DATA SUMMARY - DRY SEASON".center(62) + "║")
print("║" + " "*62 + "║")
print("╚" + "═"*62 + "╝")
print(f"  Years analyzed:        {years[0]} - {years[-1]} ({len(years)} years)")
print(f"  Average OLS R²:        {avg_dry_ols:.4f}")
print(f"  Average GWR R²:        {avg_dry_gwr:.4f}")
print(f"  Improvement:           {improvement_dry:.2f}%")
print(f"  Min OLS R²:            {np.min(dry_ols):.4f}")
print(f"  Max OLS R²:            {np.max(dry_ols):.4f}")
print(f"  Min GWR R²:            {np.min(dry_gwr):.4f}")
print(f"  Max GWR R²:            {np.max(dry_gwr):.4f}")

print("\n" + "╔" + "═"*62 + "╗")
print("║" + " "*62 + "║")
print("║" + "DATA SUMMARY - WET SEASON".center(62) + "║")
print("║" + " "*62 + "║")
print("╚" + "═"*62 + "╝")
print(f"  Years analyzed:        {years[0]} - {years[-1]} ({len(years)} years)")
print(f"  Average OLS R²:        {avg_wet_ols:.4f}")
print(f"  Average GWR R²:        {avg_wet_gwr:.4f}")
print(f"  Improvement:           {improvement_wet:.2f}%")
print(f"  Min OLS R²:            {np.min(wet_ols):.4f}")
print(f"  Max OLS R²:            {np.max(wet_ols):.4f}")
print(f"  Min GWR R²:            {np.min(wet_gwr):.4f}")
print(f"  Max GWR R²:            {np.max(wet_gwr):.4f}")

print("\n" + "╔" + "═"*62 + "╗")
print("║" + " "*62 + "║")
print("║" + "OVERALL COMPARISON".center(62) + "║")
print("║" + " "*62 + "║")
print("╚" + "═"*62 + "╝")
diff_improvement = abs(improvement_dry - improvement_wet)
print(f"  Difference in improvement:  {diff_improvement:.2f}%")
if improvement_dry > improvement_wet:
    print(f"  → DRY season shows HIGHER improvement with GWR")
else:
    print(f"  → WET season shows HIGHER improvement with GWR")

print(f"\n  Overall Average OLS R²:     {(avg_dry_ols + avg_wet_ols) / 2:.4f}")
print(f"  Overall Average GWR R²:     {(avg_dry_gwr + avg_wet_gwr) / 2:.4f}")
print(f"  Overall Average Improvement: {((avg_dry_gwr + avg_wet_gwr) / (avg_dry_ols + avg_wet_ols) - 1) * 100:.2f}%")

print("\n" + "╔" + "═"*62 + "╗")
print("║" + " "*62 + "║")
print("║" + "✓ ALL GRAPHS CREATED SUCCESSFULLY!".center(62) + "║")
print("║" + " "*62 + "║")
print("║" + "Output files:".ljust(62) + "║")
print("║" + "  1. DRY_Season_OLS_vs_GWR_Rsquared_Trend.png".ljust(62) + "║")
print("║" + "  2. WET_Season_OLS_vs_GWR_Rsquared_Trend.png".ljust(62) + "║")
print("║" + "  3. Combined_Seasons_OLS_vs_GWR_Rsquared_Trend.png".ljust(62) + "║")
print("║" + " "*62 + "║")
print("║" + "Ready for your thesis! 🎉".center(62) + "║")
print("║" + " "*62 + "║")
print("╚" + "═"*62 + "╝")
