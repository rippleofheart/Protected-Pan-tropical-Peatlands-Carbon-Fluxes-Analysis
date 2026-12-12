import pandas as pd
import matplotlib.pyplot as plt
# === Paths ===
input_excel = r"~path/Monthly_Comparison_TC.xlsx"
output_img = r"~path/Monthly_Comparison_TC_5periods.jpg"
title = "Monthly Comparison of TC: Pre- vs Post-Restoration\n(Only <40°N)"
y_label = "MW"#"Soil Water Volumetric Content (m³/m³)"
x_label = "Month"
# === Read data ===
df = pd.read_excel(input_excel)
# === Month labels ===
month_labels = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
                "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
# === Extract mean values for each period ===
pre5 = df["pre-5yrs Mean"]
post0_5 = df["post 0-5yrs Mean"]
post5_10 = df["post 5-10yrs Mean"]
post10_15 = df["post 10–15yrs Mean"]
post15_20 = df["post 15–20yrs Mean"]
# === Plot data ===
plt.figure(figsize=(10, 6))
plt.plot(month_labels, pre5, label="Pre-restoration (–5 yrs)", marker='o')
plt.plot(month_labels, post0_5, label="Post 0–5 yrs", marker='o')
plt.plot(month_labels, post5_10, label="Post 5–10 yrs", marker='o')
plt.plot(month_labels, post10_15, label="Post 10–15 yrs", marker='o')
plt.plot(month_labels, post15_20, label="Post 15–20 yrs", marker='o')
plt.xlabel(x_label)
plt.ylabel(y_label)
plt.title(title)
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(output_img, dpi=300)
plt.close()

print("Image saved: ", output_img)
