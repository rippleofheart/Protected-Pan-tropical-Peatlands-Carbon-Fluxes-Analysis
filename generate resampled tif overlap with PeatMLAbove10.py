
import numpy as np
from osgeo import gdal, osr
# Original resampling function
def resample_tif(input_tif, reference_tif, output_tif):
    # Open the input TIFF (A.tif)
    input_ds = gdal.Open(input_tif)
    input_band = input_ds.GetRasterBand(1)
    input_data = input_band.ReadAsArray()

    # Open the reference TIFF (B.tif) and retrieve its resolution and geospatial information
    reference_ds = gdal.Open(reference_tif)
    geotransform = reference_ds.GetGeoTransform()
    projection = reference_ds.GetProjection()

    # Get the reference raster dimensions
    ref_x_size = reference_ds.RasterXSize
    ref_y_size = reference_ds.RasterYSize

    # Create the output raster (C.tif) using GDAL resampling and the reference TIFF geospatial information and dimensions
    driver = gdal.GetDriverByName('GTiff')
    output_ds = driver.Create(output_tif, ref_x_size, ref_y_size, 1, gdal.GDT_Float32)

    # Set the output geotransform and projection to match the reference TIFF
    output_ds.SetGeoTransform(geotransform)
    output_ds.SetProjection(projection)

    # Reproject using nearest-neighbor interpolation
    gdal.ReprojectImage(input_ds, output_ds,
                        input_ds.GetProjection(), projection,
                        gdal.GRA_NearestNeighbour)
    # Release resources
    input_ds = None
    reference_ds = None
    output_ds = None

    print(f"Resampled {input_tif} to {output_tif} based on {reference_tif} using nearest neighbor interpolation.")
# Additional step: generate D.tif
def generate_d_tif(b_tif, c_tif, output_tif):
    # Open B.tif and C.tif
    b_ds = gdal.Open(b_tif)
    b_band = b_ds.GetRasterBand(1)
    b_data = b_band.ReadAsArray()

    c_ds = gdal.Open(c_tif)
    c_band = c_ds.GetRasterBand(1)
    c_data = c_band.ReadAsArray()[:1502,:3600]

    # Check whether B.tif and C.tif have matching dimensions
    # if b_data.shape != c_data.shape:
    #     raise ValueError("B.tif and C.tif must have the same dimensions.")

    # Generate D.tif data according to the specified condition
    # d_data = np.where(b_data == 1, c_data*1000/3, -100) # 20250424 Convert CO2 units from kgC/m2/month to gC/m2/day
    # d_data = np.where(b_data == 1, c_data * 100 / 3, -100)  # 20260714 Convert CO2 units from kgC/m2/month to gC/m2/day
    # d_data = np.where(b_data == 1, c_data*64800000, -100) # Convert CH4 units during masking (20250421)
    # 20260723 Use this for SiB4
    d_data = np.where(b_data == 1, c_data, -100) # d_data = np.where(b_data == 1, c_data*64800000, -100)
    # d_data = np.where(b_data == 1, c_data/10000, -100) # 20250507 Divide by 10000 to restore the original NDVI and EVI scales 20250507
    # d_data = np.where(b_data == 1, c_data*1000/30,-100) # 20260713: For N2O, convert from kg/m2/month to gN2O/m2/day  # 20250513 SiB4 units have already been converted
    # Create output D.tif and set its geospatial information
    driver = gdal.GetDriverByName('GTiff')
    output_ds = driver.Create(output_tif, b_ds.RasterXSize, b_ds.RasterYSize, 1, gdal.GDT_Float32)
    output_ds.SetGeoTransform(b_ds.GetGeoTransform())
    output_ds.SetProjection(b_ds.GetProjection())

    # Write the generated data to D.tif
    output_band = output_ds.GetRasterBand(1)
    output_band.WriteArray(d_data)

    # Set the NoData value for subsequent processing
    output_band.SetNoDataValue(-100)

    # Release resources
    b_ds = None
    c_ds = None
    output_ds = None

    print(f"Generated {output_tif} based on conditions from {b_tif} and values from {c_tif}.")

# 20260723
years = range(2001,2019)

months = range(1,13)
#20250627
for year in years:
    for month in months:
        # Example usage
        input_tif =r'~path/NEE_{}_{:02d}.tif'.format(year,month)
        reference_tif = r'~path/PeatML_above10_Resampled_10degree.tif'
        resampled_tif = r'~path/NEE_{}_{:02d}.tif'.format(year,month)
        output_tif_d = r'~path/NEE_{}_{:02d}.tif'.format(year,month)
        # input_tif = r'~path/CO2_{}_{:02d}.tif'.format(year,month) # r'~path/EVI_{}_{:02d}.tif'.format(year,month) # 20250507r'~path/CO2_{}_{:02d}.tif'.format(year,month)# 20250424 r'~path/CH4_{}_{:02d}.tif'.format(year,month) # 20250421 #r'~path/cams73_v22r2_ch4_flux_surface_satellite_mm_{}{:02d}.tif'.format(year,month)
        # reference_tif = r'~path/PeatML_above10_Resampled_10degree.tif'
        # resampled_tif = r'~path/CO2_{}_{:02d}.tif'.format(year,month) # 20260714 # r'~path/EVI_{}_{:02d}.tif'.format(year,month)#20250507 r'~path/CO2_{}_{:02d}.tif'.format(year,month)# 20250424r'~path/CH4_{}_{:02d}.tif'.format(year,month)
        # output_tif_d = r'~path/CO2_{}_{:02d}.tif'.format(year,month) # r'~path/EVI_{}_{:02d}.tif'.format(year,month)# 20250424 r'~path/CH4_{}_{:02d}.tif'.format(year,month)# r'~path/CO2_inversion_{}_{:02d}.tif'.format(year,month)

        # 20260713 N2O
        # input_tif = r'~path/{}_{:02d}.tif'.format(year,month)
        # reference_tif = r'~path/PeatML_above10_Resampled_10degree.tif'
        # resampled_tif = r'~path/N2O_{}_{:02d}.tif'.format(year,month)
        # output_tif_d = r'~path/N2O_{}_{:02d}.tif'.format(year,month)
        # Resample A.tif
        resample_tif(input_tif, reference_tif, resampled_tif)

        # Generate D.tif
        generate_d_tif(reference_tif, resampled_tif, output_tif_d)

# # 20250611
# for year in years:
#     for month in months:
#         # Example usage
#         input_tif =r'~path/VPD_{}_{:02d}.tif'.format(year,month)
#         reference_tif = r'~path/PeatML_above10_Resampled_10degree.tif'
#         resampled_tif = r'~path/VPD_{}_{:02d}.tif'.format(year,month)
#         output_tif_d = r'~path/VPD_{}_{:02d}.tif'.format(year,month)
#         # Resample A.tif
#         resample_tif(input_tif, reference_tif, resampled_tif)
#
#         # Generate D.tif
#         generate_d_tif(reference_tif, resampled_tif, output_tif_d)



# 20250513
# for year in years:
#     for month in months:
#         # Example usage
#         input_tif =r'~path/SiB4_{}_{:02d}.tif'.format(year,month) # 20250507r'~path/CO2_{}_{:02d}.tif'.format(year,month)# 20250424 r'~path/CH4_{}_{:02d}.tif'.format(year,month) # 20250421 #r'~path/cams73_v22r2_ch4_flux_surface_satellite_mm_{}{:02d}.tif'.format(year,month)
#         reference_tif = r'~path/PeatML_above10_Resampled_10degree.tif'
#         resampled_tif = r'~path/SiB4_{}_{:02d}.tif'.format(year,month)#20250507 r'~path/CO2_{}_{:02d}.tif'.format(year,month)# 20250424r'~path/CH4_{}_{:02d}.tif'.format(year,month)
#         output_tif_d = r'~path/SiB4_{}_{:02d}.tif'.format(year,month)# 20250424 r'~path/CH4_{}_{:02d}.tif'.format(year,month)# r'~path/CO2_inversion_{}_{:02d}.tif'.format(year,month)
#
#         # Resample A.tif
#         resample_tif(input_tif, reference_tif, resampled_tif)
#
#         # Generate D.tif
#         generate_d_tif(reference_tif, resampled_tif, output_tif_d)


# # 20250421 years = range(2003,2019)
# years = range(2001,2023)
#
# months = range(1,13)
# for year in years:
#     for month in months:
#         # Example usage
#         input_tif =r'~path/EVI_{}_{:02d}.tif'.format(year,month) # 20250507r'~path/CO2_{}_{:02d}.tif'.format(year,month)# 20250424 r'~path/CH4_{}_{:02d}.tif'.format(year,month) # 20250421 #r'~path/cams73_v22r2_ch4_flux_surface_satellite_mm_{}{:02d}.tif'.format(year,month)
#         reference_tif = r'~path/PeatML_above10_Resampled_10degree.tif'
#         resampled_tif = r'~path/EVI_{}_{:02d}.tif'.format(year,month)#20250507 r'~path/CO2_{}_{:02d}.tif'.format(year,month)# 20250424r'~path/CH4_{}_{:02d}.tif'.format(year,month)
#         output_tif_d = r'~path/EVI_{}_{:02d}.tif'.format(year,month)# 20250424 r'~path/CH4_{}_{:02d}.tif'.format(year,month)# r'~path/CO2_inversion_{}_{:02d}.tif'.format(year,month)
#
#         # Resample A.tif
#         resample_tif(input_tif, reference_tif, resampled_tif)
#
#         # Generate D.tif
#         generate_d_tif(reference_tif, resampled_tif, output_tif_d)
'''
for year in years:
    for month in months:
        # Example usage
        input_tif = r'~path/cams73_v22r2_ch4_flux_surface_satellite_mm_{}{:02d}.tif'.format(year,month)
        reference_tif = r'~path/PeatML_above10.tif'
        resampled_tif = r'~path/cams73_v22r2_ch4_flux_surface_satellite_mm_resampled_{}_{:02d}.tif'.format(year,month)
        output_tif_d = r'~path/cams73_v22r2_ch4_flux_surface_satellite_mm_resampled_overlappedwith_PeatML{}_{:02d}.tif'.format(year,month)

        # Resample A.tif
        resample_tif(input_tif, reference_tif, resampled_tif)

        # Generate D.tif
        generate_d_tif(reference_tif, resampled_tif, output_tif_d)
'''