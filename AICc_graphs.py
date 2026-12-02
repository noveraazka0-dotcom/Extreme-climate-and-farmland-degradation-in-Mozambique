import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ============================================================
# READ EXCEL
# ============================================================

excel_file = "AICc.xlsx"

df = pd.read_excel(excel_file)

df['Year'] = df['Year'].ffill()
df['Model'] = df['Model'].ffill()

dry = df[df['Season'] == 'Dry']
wet = df[df['Season'] == 'Wet']

dry = dry.pivot(index='Year',
                columns='Model',
                values='AICc')

wet = wet.pivot(index='Year',
                columns='Model',
                values='AICc')

years = dry.index.astype(int)

plt.rcParams['font.family'] = 'Times New Roman'

# ============================================================
# FUNCTION
# ============================================================

def dumbbell_plot(data, season, outfile):

    fig, ax = plt.subplots(figsize=(14,8))

    y = np.arange(len(data))

    # connecting lines
    for i in range(len(data)):
        ax.plot(
            [data['OLS'].iloc[i], data['GWR'].iloc[i]],
            [y[i], y[i]],
            color='gray',
            linewidth=2,
            zorder=1
        )

    # OLS
    ax.scatter(
        data['OLS'],
        y,
        s=90,
        color='#D85A30',
        label='OLS',
        zorder=3
    )

    # GWR
    ax.scatter(
        data['GWR'],
        y,
        s=90,
        color='#185FA5',
        label='GWR',
        zorder=3
    )

    ax.set_yticks(y)
    ax.set_yticklabels(years, fontsize=12)

    ax.set_xlabel("AICc", fontsize=16, fontweight='bold')
    ax.set_ylabel("Year", fontsize=16, fontweight='bold')

    ax.tick_params(axis='x', labelsize=12)

    ax.legend(fontsize=13)

    ax.grid(False)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    ax.spines['left'].set_linewidth(1.2)
    ax.spines['bottom'].set_linewidth(1.2)

    # Average reduction
    reduction = (data['OLS'] - data['GWR']).mean()

    ax.text(
        0.02,
        0.98,
        f'Average AICc Reduction\n{reduction:.2f}',
        transform=ax.transAxes,
        fontsize=12,
        verticalalignment='top',
        bbox=dict(facecolor='white',
                  edgecolor='black',
                  alpha=0.7)
    )

    plt.tight_layout()

    plt.savefig(outfile,
                dpi=300,
                bbox_inches='tight')

    plt.close()

# ============================================================
# DRY
# ============================================================

dumbbell_plot(
    dry,
    "Dry",
    "Dry_Dumbbell_AICc.png"
)

# ============================================================
# WET
# ============================================================

dumbbell_plot(
    wet,
    "Wet",
    "Wet_Dumbbell_AICc.png"
)

# ============================================================
# COMBINED
# ============================================================

fig, (ax1, ax2) = plt.subplots(1,2,figsize=(18,10))

for ax, data, label in zip(
    [ax1, ax2],
    [dry, wet],
    ['Dry Season','Wet Season']
):

    y = np.arange(len(data))

    for i in range(len(data)):
        ax.plot(
            [data['OLS'].iloc[i], data['GWR'].iloc[i]],
            [y[i], y[i]],
            color='gray',
            linewidth=2
        )

    ax.scatter(
        data['OLS'],
        y,
        s=80,
        color='#D85A30',
        label='OLS',
        zorder=3
    )

    ax.scatter(
        data['GWR'],
        y,
        s=80,
        color='#185FA5',
        label='GWR',
        zorder=3
    )

    ax.set_yticks(y)
    ax.set_yticklabels(years, fontsize=11)

    ax.set_xlabel("AICc",
                  fontsize=15,
                  fontweight='bold')

    ax.set_ylabel("Year",
                  fontsize=15,
                  fontweight='bold')

    ax.text(
        0.5,
        1.03,
        label,
        transform=ax.transAxes,
        ha='center',
        fontsize=15,
        fontweight='bold'
    )

    ax.legend(fontsize=12)

    ax.grid(False)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    ax.spines['left'].set_linewidth(1.2)
    ax.spines['bottom'].set_linewidth(1.2)

plt.tight_layout()

plt.savefig(
    "Combined_Dumbbell_AICc.png",
    dpi=300,
    bbox_inches='tight'
)

plt.show()