import os
import numpy as np
from osgeo import gdal,osr
from netCDF4 import Dataset
from glob import glob

def nc_to_tif_single_ch4(nc_file_path, output_file):
    # Open the NetCDF file
    ds = Dataset(nc_file_path)

    # Extract the 'ch4_emis_total' variable
    ch4_emis_total = np.array(ds.variables['flux_apos_bio'])  # Shape = (143, 144) (lat,lon)
    latitudes = ds.variables['latitude'][:]
    longitudes = ds.variables['longitude'][:]

    # Define GeoTransform for WGS84
    lon_res = (longitudes[-1] - longitudes[0]) / (len(longitudes) - 1) # 2.5
    lat_res = -(latitudes[0] - latitudes[-1]) / (len(latitudes) - 1) # 1.267605633802816

    print(lon_res,lat_res)
    geotransform = (longitudes[0] , lon_res, 0, latitudes[-1] , 0, -lat_res)

    # Set the spatial reference
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(4326)  # WGS84

    # Create the TIFF file
    driver = gdal.GetDriverByName('GTiff')
    out_tif = driver.Create(output_file, ch4_emis_total.shape[1], ch4_emis_total.shape[0], 1, gdal.GDT_Float32)

    # Set GeoTransform and Projection
    out_tif.SetGeoTransform(geotransform)
    out_tif.SetProjection(srs.ExportToWkt())

    # Write data (flip latitude to match north-south orientation)
    out_tif.GetRasterBand(1).WriteArray(np.flipud(ch4_emis_total))

    # Set NoData value
    out_tif.GetRasterBand(1).SetNoDataValue(-9999)

    # Close the file
    out_tif.FlushCache()
    out_tif = None

    # Close the NetCDF file
    ds.close()


# Example of how to call the function
nc_paths = glob(r'~path/*.nc')
for nc_file_path in nc_paths:
    # nc_file_path = r'~path/cams73_v22r2_ch4_flux_surface_mm_200301.nc'  # Replace with the actual path

    output_file = r'~path/CO2_{}_{}.tif'.format(nc_file_path[-9:-5],nc_file_path[-5:-3])  # Replace with the desired output path

    nc_to_tif_single_ch4(nc_file_path, output_file)
