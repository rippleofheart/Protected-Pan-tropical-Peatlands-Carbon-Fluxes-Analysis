import os
import numpy as np
from osgeo import gdal
import matplotlib
import matplotlib.pyplot as plt

# -----------------------------
# Global font: Times New Roman
# -----------------------------
matplotlib.rcParams["font.family"] = "serif"
matplotlib.rcParams["font.serif"] = ["Times New Roman"]
matplotlib.rcParams["mathtext.fontset"] = "stix"   # Use STIX with Times for consistent superscript rendering
matplotlib.rcParams["axes.unicode_minus"] = False  # Use an ASCII hyphen for minus signs to ensure compatibility with Times
def mean_ci95(vals):
    """
    Compute mean and 95% CI (normal approximation).
    """
    n = vals.size
    if n < 2:
        return np.nan, np.nan, np.nan
    mean = np.mean(vals)
    std = np.std(vals, ddof=1)
    sem = std / np.sqrt(n)
    ci_low = mean - 1.96 * sem
    ci_high = mean + 1.96 * sem
    return mean, ci_low, ci_high
# -----------------------------
# User inputs
# -----------------------------
tif_path =r"~path/protected peatlands methane flux map between 2001 and 2023.tif" #r'~path/protected peatlands NEE sib4 gcm2year.tif'# r"~path/protected peatlands methane flux map between 2001 and 2023.tif"

# If you want to force a specific geotransform (instead of the one stored in the tif),
# keep this as given; otherwise set FORCE_GEOTRANSFORM = None
FORCE_GEOTRANSFORM = (-179.99996439498122, 0.1, 0.0, 90.0, 0.0, -0.1)

# Order of regions from left to right in the boxplot:
# Tropical central and South America -> Central Africa -> Southeast Asia -> Pan-Tropical
regions = {
    "Tropical Central and South America": (-102.43, 36.88, -51.63, -10.22),  # Formerly Southern USA and Amazon
    "Tropical Africa": (10.47, 12.96, 37.42, -4.57),                          # Formerly Congo
    "Southeast Asia": (83.82, 28.46, 149.21, -12.08),                        # Formerly SEA
    "Pan-Tropical": (-180.0, 40.0, 180.0, -40.0),
}

y_label ="Methane Flux after Protection (g C m⁻² yr⁻¹)" #"Methane Flux after Protection (g C m⁻² yr⁻¹)"
title = "Methane Flux by Region"


# -----------------------------
# Helpers
# -----------------------------
def lonlat_to_pixel(gt, lon, lat):
    """
    For north-up rasters with no rotation: gt = (x0, px_w, 0, y0, 0, px_h)
    where px_h is negative for north-up.
    """
    x0, px_w, rx, y0, ry, px_h = gt
    if abs(rx) > 1e-12 or abs(ry) > 1e-12:
        raise ValueError("This helper assumes no rotation in geotransform (gt[2]=gt[4]=0).")

    x = (lon - x0) / px_w
    y = (lat - y0) / px_h  # px_h is negative, so this works for north-up
    return int(np.floor(x)), int(np.floor(y))


def clamp_window(xoff, yoff, xsize, ysize, x_max, y_max):
    """Clamp read window to raster bounds."""
    xoff2 = max(0, xoff)
    yoff2 = max(0, yoff)
    xend = min(x_max, xoff + xsize)
    yend = min(y_max, yoff + ysize)
    xsize2 = max(0, xend - xoff2)
    ysize2 = max(0, yend - yoff2)
    return xoff2, yoff2, xsize2, ysize2


def read_region_values(ds, gt, bbox, band_index=1):
    left, top, right, bottom = bbox

    # Convert bbox corners to pixel indices
    x1, y1 = lonlat_to_pixel(gt, left, top)
    x2, y2 = lonlat_to_pixel(gt, right, bottom)

    # Make a proper window (xoff, yoff, xsize, ysize)
    xoff = min(x1, x2)
    yoff = min(y1, y2)
    xend = max(x1, x2)
    yend = max(y1, y2)
    xsize = (xend - xoff) + 1
    ysize = (yend - yoff) + 1

    band = ds.GetRasterBand(band_index)
    nodata = band.GetNoDataValue()

    # Clamp to dataset bounds
    x_max = ds.RasterXSize
    y_max = ds.RasterYSize
    xoff, yoff, xsize, ysize = clamp_window(xoff, yoff, xsize, ysize, x_max, y_max)
    if xsize <= 0 or ysize <= 0:
        return np.array([], dtype=float)

    arr = band.ReadAsArray(xoff, yoff, xsize, ysize).astype(np.float64)

    # Mask NoData and NaN
    if nodata is not None:
        arr[arr == nodata] = np.nan

    vals = arr.ravel()
    vals = vals[~np.isnan(vals)]
    return vals


# -----------------------------
# Main
# -----------------------------
gdal.UseExceptions()
ds = gdal.Open(tif_path, gdal.GA_ReadOnly)
if ds is None:
    raise FileNotFoundError(f"Could not open: {tif_path}")

gt = FORCE_GEOTRANSFORM if FORCE_GEOTRANSFORM is not None else ds.GetGeoTransform()

# Extract values for each region
region_names = list(regions.keys())
data = []
counts = []
stats = {}  # Store results for later use
for name in region_names:
    vals = read_region_values(ds, gt, regions[name], band_index=1)
    data.append(vals)
    counts.append(vals.size)
    mean, ci_low, ci_high = mean_ci95(vals)
    stats[name] = {
        "n": vals.size,
        "mean": mean,
        "ci_low": ci_low,
        "ci_high": ci_high,
    }

    print(
        f"{name:35s} | n = {vals.size:7d} | "
        f"mean = {mean:8.2f} | "
        f"95% CI = [{ci_low:8.2f}, {ci_high:8.2f}]"
    )

ds = None  # close dataset

fig, ax = plt.subplots(figsize=(9, 5))

# Colors match the regional boxes on the map:
# Americas = blue, Central Africa/Congo = green, Southeast Asia = orange, Pan-Tropical = neutral gray
colors = {
    "Tropical Central and South America": "#4C72B0",  # Blue (Americas box on the map)
    "Tropical Africa": "#55A868",                       # Green (Congo/Central Africa box on the map)
    "Southeast Asia": "#DD8452",                       # Orange (Southeast Asia box on the map)
    "Pan-Tropical": "#A6A6A6",                         # Soft neutral gray
}

# --- Boxplot (showmeans=True adds red mean markers; the central black line is the median) ---
bp = ax.boxplot(
    data,
    labels=[f"{n}\n(n={c})" for n, c in zip(region_names, counts)],
    showfliers=False,
    widths=0.45,
    patch_artist=True,
    showmeans=True,                       # Show means
    meanprops=dict(                       # Mean marker style: hollow red circles
        marker="o",
        markerfacecolor="none",
        markeredgecolor="red",
        markeredgewidth=1.4,
        markersize=8,
    ),
    boxprops=dict(edgecolor="black", linewidth=1.2),
    whiskerprops=dict(color="black", linewidth=1.2),
    capprops=dict(color="black", linewidth=1.2),
    medianprops=dict(color="black", linewidth=1.6),
)

# Fill colors (only the fill is colored)
for patch, name in zip(bp["boxes"], region_names):
    patch.set_facecolor(colors[name])
    patch.set_alpha(0.9)

# Draw red mean markers above the scatter points to keep them visible
for mean_marker in bp["means"]:
    mean_marker.set_zorder(5)

# --- Scatter points (same color with greater transparency) ---
rng = np.random.default_rng(42)
max_points = 6000

for i, (vals, name) in enumerate(zip(data, region_names), start=1):
    if vals.size == 0:
        continue
    if vals.size > max_points:
        vals = vals[rng.choice(vals.size, max_points, replace=False)]
    jitter = rng.normal(0, 0.06, size=vals.size)
    ax.scatter(
        i + jitter,
        vals,
        s=18,
        color=colors[name],
        alpha=0.35,
        edgecolors="none",
        zorder=2,
    )

# --- Zero reference line ---
ax.axhline(0, color="black", linestyle="--", linewidth=1)

# --- Axes and labels ---
ax.set_ylabel(y_label)
ax.set_title(title)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_color("black")
ax.spines["bottom"].set_color("black")

ax.tick_params(axis="both", colors="black")

plt.tight_layout()
plt.show()


# 20260605
# import os
# import numpy as np
# from osgeo import gdal
# import matplotlib.pyplot as plt
# def mean_ci95(vals):
#     """
#     Compute mean and 95% CI (normal approximation).
#     """
#     n = vals.size
#     if n < 2:
#         return np.nan, np.nan, np.nan
#     mean = np.mean(vals)
#     std = np.std(vals, ddof=1)
#     sem = std / np.sqrt(n)
#     ci_low = mean - 1.96 * sem
#     ci_high = mean + 1.96 * sem
#     return mean, ci_low, ci_high
# # -----------------------------
# # User inputs
# # -----------------------------
# tif_path = r"~path/restored peatlands total carbon budget box plot between 2001 and 2023.tif"
#
# # If you want to force a specific geotransform (instead of the one stored in the tif),
# # keep this as given; otherwise set FORCE_GEOTRANSFORM = None
# FORCE_GEOTRANSFORM = (-179.99996439498122, 0.1, 0.0, 90.0, 0.0, -0.1)
#
# regions = {
#     "Congo": (10.47, 12.96, 37.42, -4.57),  # left, top, right, bottom
#     "SEA": (83.82, 28.46, 149.21, -12.08),
#     "Southern USA and Amazon": (-102.43, 36.88, -51.63, -10.22),
#     "Pan-Tropical": (-180.0, 40.0, 180.0, -40.0),
# }
#
# y_label = "Carbon Budget (tC/ha)"
# title = "Total Carbon Budget in Restored Peatlands by Region"
# # -----------------------------
# # Helpers
# # -----------------------------
# def lonlat_to_pixel(gt, lon, lat):
#     """
#     For north-up rasters with no rotation: gt = (x0, px_w, 0, y0, 0, px_h)
#     where px_h is negative for north-up.
#     """
#     x0, px_w, rx, y0, ry, px_h = gt
#     if abs(rx) > 1e-12 or abs(ry) > 1e-12:
#         raise ValueError("This helper assumes no rotation in geotransform (gt[2]=gt[4]=0).")
#
#     x = (lon - x0) / px_w
#     y = (lat - y0) / px_h  # px_h is negative, so this works for north-up
#     return int(np.floor(x)), int(np.floor(y))
#
#
# def clamp_window(xoff, yoff, xsize, ysize, x_max, y_max):
#     """Clamp read window to raster bounds."""
#     xoff2 = max(0, xoff)
#     yoff2 = max(0, yoff)
#     xend = min(x_max, xoff + xsize)
#     yend = min(y_max, yoff + ysize)
#     xsize2 = max(0, xend - xoff2)
#     ysize2 = max(0, yend - yoff2)
#     return xoff2, yoff2, xsize2, ysize2
#
#
# def read_region_values(ds, gt, bbox, band_index=1):
#     left, top, right, bottom = bbox
#
#     # Convert bbox corners to pixel indices
#     x1, y1 = lonlat_to_pixel(gt, left, top)
#     x2, y2 = lonlat_to_pixel(gt, right, bottom)
#
#     # Make a proper window (xoff, yoff, xsize, ysize)
#     xoff = min(x1, x2)
#     yoff = min(y1, y2)
#     xend = max(x1, x2)
#     yend = max(y1, y2)
#     xsize = (xend - xoff) + 1
#     ysize = (yend - yoff) + 1
#
#     band = ds.GetRasterBand(band_index)
#     nodata = band.GetNoDataValue()
#
#     # Clamp to dataset bounds
#     x_max = ds.RasterXSize
#     y_max = ds.RasterYSize
#     xoff, yoff, xsize, ysize = clamp_window(xoff, yoff, xsize, ysize, x_max, y_max)
#     if xsize <= 0 or ysize <= 0:
#         return np.array([], dtype=float)
#
#     arr = band.ReadAsArray(xoff, yoff, xsize, ysize).astype(np.float64)
#
#     # Mask NoData and NaN
#     if nodata is not None:
#         arr[arr == nodata] = np.nan
#
#     vals = arr.ravel()
#     vals = vals[~np.isnan(vals)]
#     return vals
#
#
# # -----------------------------
# # Main
# # -----------------------------
# gdal.UseExceptions()
# ds = gdal.Open(tif_path, gdal.GA_ReadOnly)
# if ds is None:
#     raise FileNotFoundError(f"Could not open: {tif_path}")
#
# gt = FORCE_GEOTRANSFORM if FORCE_GEOTRANSFORM is not None else ds.GetGeoTransform()
#
# # Extract values for each region
# region_names = list(regions.keys())
# data = []
# counts = []
# # Extract values for each region
# region_names = list(regions.keys())
# data = []
# counts = []
# stats = {}  # Store results for later use
# for name in region_names:
#     vals = read_region_values(ds, gt, regions[name], band_index=1)
#     data.append(vals)
#     counts.append(vals.size)
#     mean, ci_low, ci_high = mean_ci95(vals)
#     stats[name] = {
#         "n": vals.size,
#         "mean": mean,
#         "ci_low": ci_low,
#         "ci_high": ci_high,
#     }
#
#     print(
#         f"{name:25s} | n = {vals.size:7d} | "
#         f"mean = {mean:8.2f} | "
#         f"95% CI = [{ci_low:8.2f}, {ci_high:8.2f}]"
#     )
#
# ds = None  # close dataset
#
# fig, ax = plt.subplots(figsize=(9, 5))
#
# region_names = list(regions.keys())
#
# # Journal-style muted solid colors
# colors = {
#     "Central Africa": "#BDBDBD",                  # Gray (matching Arctic)
#     "Southeast Asia": "#4C72B0",                    # Blue (matching Boreal)
#     "Tropical central and South America": "#55A868",# Green (matching Temperate)
#     "Pan-Tropical": "#DD8452",           # Orange (matching Tropical)
# }
#
# # --- Boxplot (key settings) ---
# bp = ax.boxplot(
#     data,
#     labels=[f"{n}\n(n={c})" for n, c in zip(region_names, counts)],
#     showfliers=False,
#     widths=0.45,
#     patch_artist=True,
#     boxprops=dict(edgecolor="black", linewidth=1.2),
#     whiskerprops=dict(color="black", linewidth=1.2),
#     capprops=dict(color="black", linewidth=1.2),
#     medianprops=dict(color="black", linewidth=1.6),
# )
#
# # Fill colors (only the fill is colored)
# for patch, name in zip(bp["boxes"], region_names):
#     patch.set_facecolor(colors[name])
#     patch.set_alpha(0.9)
#
# # --- Scatter points (same color with greater transparency) ---
# rng = np.random.default_rng(42)
# max_points = 6000
#
# for i, (vals, name) in enumerate(zip(data, region_names), start=1):
#     if vals.size == 0:
#         continue
#     if vals.size > max_points:
#         vals = vals[rng.choice(vals.size, max_points, replace=False)]
#     jitter = rng.normal(0, 0.06, size=vals.size)
#     ax.scatter(
#         i + jitter,
#         vals,
#         s=18,
#         color=colors[name],
#         alpha=0.35,
#         edgecolors="none",
#         zorder=2,
#     )
#
# # --- Zero reference line (journal-style) ---
# ax.axhline(0, color="black", linestyle="--", linewidth=1)
#
# # --- Axes and labels ---
# ax.set_ylabel("Total Carbon Flux after Protection (g C m⁻² yr⁻¹")
# ax.set_title("Total Carbon Flux by Region")
#
# ax.spines["top"].set_visible(False)
# ax.spines["right"].set_visible(False)
# ax.spines["left"].set_color("black")
# ax.spines["bottom"].set_color("black")
#
# ax.tick_params(axis="both", colors="black")
#
# plt.tight_layout()
# plt.show()


