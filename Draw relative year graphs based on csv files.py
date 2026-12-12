import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ========== Edit paths here ==========
INPUT_PATH =r'~path'# r'~path' # r'~path' #20260720 r"~path"
OUTPUT_DIR = r'~path'#r'~path' #r'~path' #20260720 r"~path" #95cirelativeyear   nocirelativeyear
# ====================================

# Ensure the output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ========== Toggle: whether to use 95% CI ==========
USE_95CI = False  # True = plot 95% CI; False = do not plot 95% CI
# =========================================

fns =['frp']# 20261212    #['NEE']  #['NEE']#['ssrd', 'tp', 'FRP', 'EVI', 'swvl12','totalcarbon','CH4','CO2']

# Configuration dictionary for geoscience units and figure labels
LABEL_CONFIG = {
    'ssrd': {
        'name': 'Surface Solar Radiation Downwards',
        'ylabel': 'SSRD (J m⁻²)'
    },
    'tp': {
        'name': 'Total Precipitation',
        'ylabel': 'Total Precipitation (m)'
    },
    'FRP': {
        'name': 'Fire Radiative Power',
        'ylabel': 'FRP (MW)'
    },
    'EVI': {
        'name': 'Enhanced Vegetation Index',
        'ylabel': 'EVI (Dimensionless)'
    },
    'swvl12': {
        'name': 'Soil Water Volume (Layer 1&2)',
        'ylabel': 'Volumetric Soil Moisture (m³ m⁻³)'
    },
    'totalcarbon': {
        'name': 'TOTAL CARBON FLUX (CO₂+CH₄)',
        'ylabel': 'Total Carbon Flux (g C m⁻² yr⁻¹)'
    },
    'CO2': {
        'name': 'Carbon Dioxide (CO₂) FLUX ',
        'ylabel': 'Carbon Dioxide Flux (g C m⁻² yr⁻¹)'
    },
    'CH4': {
        'name': 'Methane (CH₄) FLUX ',
        'ylabel': 'Methane Flux (g C m⁻² yr⁻¹)'
    },
    'NEE': {
        'name': 'Carbon Dioxide (CO₂) FLUX ',
        'ylabel': 'Carbon Dioxide Flux (g C m⁻² yr⁻¹)'
    }
}

for fn in fns:
    # Get the formal name and units of the current variable, or use defaults if no match is found
    current_config = LABEL_CONFIG.get(fn, {'name': fn, 'ylabel': f'{fn} (Units)'})

    # Define the four CSV files
    files = {
        'Tropical Central and South America': 'Southern USA and Amazon_{}_stats.csv'.format(fn),
        'Tropical Africa': 'Congo_{}_stats.csv'.format(fn),
        'Southeast Asia': 'SEA_{}_stats.csv'.format(fn)
    }

    # Define colors
    colors = {
        'Tropical Central and South America': '#6B8FBF',  # Muted blue (matching the blue box in Figure 1)
        'Tropical Africa': '#7FB07F',  # Muted green (matching the green box in Figure 1)
        'Southeast Asia': '#E8A87C'  # Muted orange (matching the orange box in Figure 1)
    }

    # X-axis range
    x_min, x_max = -5, 20

    # ==== Create figure ====
    fig, ax = plt.subplots(figsize=(14, 8))

    # Iterate over files
    for label, filename in files.items():
        filepath = os.path.join(INPUT_PATH, filename)

        # Check whether the file exists
        if not os.path.exists(filepath):
            print(f"⚠️ File not found: {filename}")
            continue

        # Read data
        df = pd.read_csv(filepath, index_col=0)

        # Get the list of relative years
        all_years = [int(col) for col in df.columns]

        # Select years from -5 to 20
        years_to_plot = [y for y in all_years if x_min <= y <= x_max]
        years_str = [str(y) for y in years_to_plot]

        # Extract mean values
        if not fn == 'TOTALCARBON':
            mean_vals = df.loc['Mean', years_str].values*0.1 # 20261212 frp corrected
        else:
            mean_vals = df.loc['Mean_gc/m2/year', years_str].values
            print('Condition triggered')
        # Plot the mean line
        ax.plot(years_to_plot, mean_vals,
                color=colors[label],
                linewidth=2.5,
                marker='o',
                markersize=5,
                label=label,
                zorder=3)

        # Plot 95% CI according to the toggle
        if USE_95CI:
            if not fn == 'TOTALCARBON':
                ci_lower = df.loc['CI_lower', years_str].values
                ci_upper = df.loc['CI_upper', years_str].values
            else:
                ci_lower = df.loc['CI_lower_gc/m2/year', years_str].values
                ci_upper = df.loc['CI_upper_gc/m2/year', years_str].values
            print(f"ci_lower shape: {ci_lower.shape}, ci_upper shape: {ci_upper.shape}")
            print(f"ci_lower : {ci_lower[0]}, ci_upper : {ci_upper[0]}")

            ax.fill_between(years_to_plot, ci_lower, ci_upper,
                            color=colors[label],
                            alpha=0.2,
                            zorder=2)

        print(f"✅ {label} ({fn}): Mean range [{np.min(mean_vals):.2f}, {np.max(mean_vals):.2f}]")

    # ==== Figure styling ====
    # If all values are above zero (e.g., FRP, EVI, tp, ssrd), the dashed horizontal line is usually below the minimum or in an unobtrusive position; retain it here as a reference.
    ax.axhline(y=0, color='black', linestyle='--', linewidth=1.1, alpha=0.4, zorder=1)

    # Use precise scientific axis labels
    ax.set_xlabel("Time relative to protection start (year)", fontsize=14, fontweight='bold')
    ax.set_ylabel(current_config['ylabel'], fontsize=14, fontweight='bold')

    # Use full variable names for a more polished title
    if USE_95CI:
        title = f"{current_config['name']} ({fn}) Across Regions\n(Mean with 95% Confidence Interval)"
        filename_suffix = "with_95CI"
    else:
        title = f"{current_config['name']} ({fn}) Across Regions"
        filename_suffix = "without_95CI"

    ax.set_title(title, fontsize=16, fontweight='bold', pad=20)

    ax.legend(loc='best', fontsize=12, framealpha=0.95, edgecolor='black')
    ax.grid(True, linestyle='--', alpha=0.4, zorder=0)
    ax.set_xlim(x_min - 0.5, x_max + 0.5)
    ax.tick_params(axis='both', which='major', labelsize=12)

    # ==== Save and close ====
    plt.tight_layout()
    output_png = os.path.join(OUTPUT_DIR, f"{fn}_3regions_{filename_suffix}.png")
    output_pdf = os.path.join(OUTPUT_DIR, f"{fn}_3regions_{filename_suffix}.pdf")

    plt.savefig(output_png, dpi=300, bbox_inches='tight')
    # plt.savefig(output_pdf, format='pdf', bbox_inches='tight') # Uncomment to save a PDF

    print(f"💾 PNG successfully saved to: {output_png}\n")
    plt.close()  # Release memory and prevent overlapping figure layers

# 20260529: After changing the carbon variable, further edits were needed and were made with Gemini.
# # ========== Edit paths here ==========
# INPUT_PATH = r"~path"# r"~path"
# OUTPUT_DIR = r"~path"
# # ====================================
#
# # ========== Toggle: whether to use 95% CI ==========
# USE_95CI = True   # True = plot 95% CI; False = do not plot 95% CI
# # =========================================
# fns = ['ssrd','tp','FRP','EVI','swvl12']
# # os.makedirs(OUTPUT_DIR, exist_ok=True)
# for fn in fns:
#     # Define the four CSV files (matching the filenames directly)
#     files = {
#         'Amazon': 'Southern USA and Amazon_{}_stats.csv'.format(fn),
#         'Congo': 'Congo_{}_stats.csv'.format(fn),
#         'SEA': 'SEA_{}_stats.csv'.format(fn),
#         #'Pan-Tropical': 'Pan-Tropical_TOTALCARBON_annual_stats.csv'
#     }
#     print(files.items())
#     # Define colors
#     colors = {
#         'Amazon': 'red',
#         'Congo': 'green',
#         'SEA': 'blue',
#         #'Pan-Tropical': 'purple'
#     }
#
#     # X-axis range
#     x_min, x_max = -5, 20
#
#     # ==== Create figure ====
#     fig, ax = plt.subplots(figsize=(14, 8))
#
#     # Iterate over files
#     for label, filename in files.items():
#         filepath = os.path.join(INPUT_PATH, filename)
#
#         # Check whether the file exists
#         if not os.path.exists(filepath):
#             print(f"⚠️ File not found: {filename}")
#             continue
#
#         # Read data
#         df = pd.read_csv(filepath, index_col=0)
#
#         # Get the list of relative years
#         all_years = [int(col) for col in df.columns]
#
#         # Select years from -5 to 20
#         years_to_plot = [y for y in all_years if x_min <= y <= x_max]
#         years_str = [str(y) for y in years_to_plot]
#
#         # Extract data from gC/m2/day to gC/m2/year  # 20260529No need to multiply by 365 here
#         mean_vals = df.loc['Mean', years_str].values #* 365
#
#         # Plot the mean line
#         ax.plot(years_to_plot, mean_vals,
#                 color=colors[label],
#                 linewidth=2.5,
#                 marker='o',
#                 markersize=5,
#                 label=label,
#                 zorder=3)
#
#         # Plot 95% CI according to the toggle
#         if USE_95CI:
#             ci_lower = df.loc['CI_lower', years_str].values #* 365 # 20260529No need to multiply by 365 here
#             ci_upper = df.loc['CI_upper', years_str].values #* 365 # 20260529No need to multiply by 365 here
#
#             ax.fill_between(years_to_plot, ci_lower, ci_upper,
#                             color=colors[label],
#                             alpha=0.2,
#                             zorder=2)
#
#         print(f"✅ {label}: Mean range [{np.min(mean_vals):.2f}, {np.max(mean_vals):.2f}]")
#
#     # ==== Figure styling ====
#     ax.axhline(y=0, color='black', linestyle='--', linewidth=1.5, alpha=0.7, zorder=1)
#
#     # Updated axis labels
#     ax.set_xlabel("Time relative to restoration start (year)", fontsize=14, fontweight='bold')
#     ax.set_ylabel("Total Carbon Flux (g C m⁻² yr⁻¹)", fontsize=14, fontweight='bold')
#
#     if USE_95CI:
#         title = f"{fn} Across Regions\n(Mean with 95% Confidence Interval)"
#         filename_suffix = "with_95CI"
#     else:
#         title = f"{fn} Across Regions"
#         filename_suffix = "without_95CI"
#
#     ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
#
#     ax.legend(loc='best', fontsize=12, framealpha=0.95, edgecolor='black')
#     ax.grid(True, linestyle='--', alpha=0.4, zorder=0)
#     ax.set_xlim(x_min - 0.5, x_max + 0.5)
#     ax.tick_params(axis='both', which='major', labelsize=12)
#
#     # ==== Save ====
#     plt.tight_layout()
#     output_png = os.path.join(OUTPUT_DIR, f"{fn}_3regions_{filename_suffix}.png")
#     output_pdf = os.path.join(OUTPUT_DIR, f"{fn}_3regions_{filename_suffix}.pdf")
#
#     plt.savefig(output_png, dpi=300, bbox_inches='tight')
#     #plt.savefig(output_pdf, format='pdf', bbox_inches='tight')
#
#     print(f"\n✅ PNG saved to: {output_png}")
#     print(f"✅ PDF saved to: {output_pdf}")
#
#     #plt.show()
#     plt.close()
#
#     plt.show()
#     plt.close()


# 20260305
# import os
# import pandas as pd
# import matplotlib.pyplot as plt
# import numpy as np
#
# # ==== Configuration parameters ====
# input_path = r"~path"
# output_dir = r"~path"
# os.makedirs(output_dir, exist_ok=True)
#
# # Define regions and variables to plot
# regions = ['Southern USA and Amazon', 'Congo', 'SEA']
# variable = 'totalcarbon'
#
# # Define colors and styles
# colors = {
#     'Southern USA and Amazon': 'red',
#     'Congo': 'green',
#     'SEA': 'blue'
# }
# labels = {
#     'Southern USA and Amazon': 'Amazon',
#     'Congo': 'Congo',
#     'SEA': 'SEA'
# }
#
# # X-axis range
# x_min, x_max = -5, 20
# relative_years = list(range(x_min, x_max + 1))
#
# # ==== Create figure ====
# plt.figure(figsize=(12, 7))
#
# # Iterate over regions
# for region in regions:
#     # Construct the file path
#     mean_file = os.path.join(input_path, f"{region}_{variable}_mean_output_2.csv")
#     ci_lower_file = os.path.join(input_path, f"{region}_{variable}_95CI_lower_output_2.csv")
#     ci_upper_file = os.path.join(input_path, f"{region}_{variable}_95CI_upper_output_2.csv")
#
#     # Check files
#     if not all(os.path.exists(f) for f in [mean_file, ci_lower_file, ci_upper_file]):
#         print(f"⚠️ Warning: {region} files are incomplete; skipping")
#         continue
#
#     # Read data
#     df_mean = pd.read_csv(mean_file, index_col=0)
#     df_lower = pd.read_csv(ci_lower_file, index_col=0)
#     df_upper = pd.read_csv(ci_upper_file, index_col=0)
#
#     # Extract data (sum across all months)
#     mean_values = [df_mean[str(year)].sum()/12 for year in relative_years]
#     ci_lower_values = [df_lower[str(year)].sum()/12 for year in relative_years]
#     ci_upper_values = [df_upper[str(year)].sum()/12 for year in relative_years]
#
#     # Plot
#     plt.plot(relative_years, mean_values, color=colors[region], linewidth=2, label=labels[region])
#     plt.fill_between(relative_years, ci_lower_values, ci_upper_values, color=colors[region], alpha=0.2)
#
# # ==== Figure settings ====
# plt.xlabel("Relative Year", fontsize=12)
# plt.ylabel("Total Carbon (g C m⁻²)", fontsize=12)
# plt.title("Total Carbon Comparison Across Regions\n(Mean with 95% Confidence Interval)", fontsize=14)
# plt.legend(loc='best', fontsize=10)
# plt.grid(True, linestyle='--', alpha=0.6)
# plt.xlim(x_min - 0.5, x_max + 0.5)
# plt.axhline(y=0, color='gray', linestyle='-', linewidth=0.5, alpha=0.5)
#
# # ==== Save ====
# plt.tight_layout()
# output_file = os.path.join(output_dir, f"{variable}_comparison_with_95CI.png")
# plt.savefig(output_file, dpi=300, bbox_inches='tight')
# # plt.savefig(os.path.join(output_dir, f"{variable}_comparison_with_95CI.pdf"), format='pdf', bbox_inches='tight')
#
# print(f"✅ Image saved to: {output_file}")
# plt.show()
# plt.close()





# 20260224
# import os
# import pandas as pd
# import matplotlib.pyplot as plt
# from glob import glob
#
# # ==== User-configurable settings ====
# # Input file path (example)
# # input_path = r"~path/Congo_CO2_mean_output_2.csv"
#
# # Output image path
# output_dir = r"~path"
# os.makedirs(output_dir, exist_ok=True)
#
# # Iterate over files
# fns = glob(r'~path/*mean*2.csv')
#
# for fn in fns:
#     region = fn.split('\\')[-1].split('_')[0]
#     variable = fn.split('\\')[-1].split('_')[1]
#     # ['CO2', 'totalcarbon', 'EVI', 'swvl12', 'FRP', 'CH4']
#     if variable == 'CH4':
#         v = 'CH₄'
#         unit =  ' (g C m⁻² yr⁻¹)'
#     elif variable == 'CO2':
#         v = 'CO₂'
#     elif variable == 'totalcarbon':
#         v = 'TC'
#     elif variable == 'EVI':
#         v = 'EVI'
#     elif variable == 'FRP':
#         v = 'FRP'
#     elif variable == 'swvl12':
#         v = 'Soil Moisture'
#
#     legend = 'Flux'
#
#     # Y-axis units and title (user-defined)
#     y_label = "{} value".format(v)
#     plot_title = "{} {} Mean (Relative Year −5 to +20)".format(region,v)
#
#     # Displayed x-axis range
#     x_min, x_max = -5, 20
#     # ===========================
#
#
#     # ==== 1. Read data ====
#     df = pd.read_csv(fn, index_col=0)
#
#     output = []
#     relative_year = [i for i in range(-5,21)]
#     for year in range(-5,21):
#
#         output.append(df[str(year)].sum()) # Correct: the first row is excluded and the figure is correct
#
#     # ==== 6. Plot data ====
#     plt.figure(figsize=(8,5))
#     plt.plot(relative_year, output, marker='o', linewidth=2)
#     plt.xlabel("Relative Year")
#     plt.ylabel(y_label)
#     plt.title(plot_title)
#     plt.legend(legend, fontsize=10, frameon=True)
#     plt.grid(True, linestyle='--', alpha=0.6)
#
#     # ==== 7. Save ====
#     filename = r'~path'+r'\{}_{}_without-std_relative-year.png'.format(region,v)
#     #save_path = os.path.join(output_dir, filename)
#     #plt.show()
#     plt.savefig(filename, dpi=300, bbox_inches='tight')
#     plt.close()
#
#     # print(f"✅ Image saved to: {save_path}")
#     print(filename)
