# Generate a CSV using the target directory, filename and relative-year matrix. Columns span -22 to +22 and rows represent months.
# Iterate over years and open the 12 monthly files, assigning each pixel's monthly values to the corresponding relative restoration year.
# 20250623
import numpy as np
import pandas
from glob import glob
import gdal
import calendar
relative_year = np.load(r'~path/restoration_relative_year.npy')
fn_data =r"~path"# r"~path" # r'~path'# r"~path" # r"~path" # r"~path"
name_file = 'CO2' # 'EVI'
output_ary = np.empty((12, 45), dtype=object)

for i in range(12):
    for j in range(45):
        output_ary[i, j] = []

def generate_mask(ul_lon,ul_lat,rd_lon,rd_lat):
    # 0.1-degree resolution; lon is longitude and lat is latitude.
    ul_row = int((90-ul_lat)//0.1)
    ul_col = int((ul_lon+180)//0.1)
    rd_row = int((90- rd_lat) // 0.1)
    rd_col = int(( rd_lon+180) // 0.1)
    row,col = rd_row -ul_row, rd_col-ul_col
    output = np.zeros([1502,3600])
    output[ul_row:rd_row,ul_col:rd_col] =np.ones([row,col])
    return output

region = 'Congo' # 'Pan-Tropical'
if region =='Congo':
    left, top, right, bottom = (10.47, 12.96, 37.42, -4.57)
elif region =='SEA':
    left, top, right, bottom = (83.82, 28.46, 149.21, -12.08)
elif region=='Southern USA and Amazon':
    left, top, right, bottom = (-102.43, 36.88, -51.63,-10.22)
elif region=='Pan-Tropical':
    left, top, right, bottom = (-180.0, 40.0, 180.0,-40)
elif region=='Indain_Ocean':
    left, top, right, bottom = (65.46,-8.0, 92.29, -40)

mask = generate_mask(left, top, right, bottom)
print(mask.sum())

# relative_year[:,:500,:] = np.ones(relative_year[:,:500,:].shape)*-100 # Select regions south of 40 degrees N
# relative_year[:,:,:] = np.ones(relative_year[:,:,:].shape)*-100 # Debugging code 20251010
relative_year = np.where(mask==1.0,relative_year,-100)
for count, year in enumerate(range(2001,2024)):
    for c,rel_yr in enumerate(range(-22,23)):
        temp = np.where(relative_year[count,:,:]==rel_yr) # rel_yr is stored as a value such as -22
        # temp = np.where(relative_year[count, :, :] == 6)
        pos = np.c_[temp[0], temp[1]]

        for month in range(1, 13):
            # "CO2_{}_{:02d}.tif".format(year,month) "MODIS_Fire_MaxFRP_{}{:02d}.tif".format(year,month)
            fn = fn_data+"/"+ "CO2_{}_{:02d}.tif".format(year,month)    ### Check this filename pattern!
            # print(fn)
            ary =  gdal.Open(fn).ReadAsArray()
            for [row,col] in pos:
                value =  ary[row,col]
                # print(value)
                # sdafasd
                output_ary[month-1,c].append(value) # 20250623 corrected
            del ary

print('Data collection complete')
mean_array= np.zeros([12,45])
std_array= np.zeros([12,45])
for i in range(12):
    for j in range(45):
        values = output_ary[i, j]
        # print(values)
        # dasfdasfasd
        if isinstance(values, list) and len(values) > 0:
            mean_array[i, j] = np.nanmean(values) # 20250623 corrected
            std_array[i, j] = np.nanstd(values)

columns = list(range(-22, 23))  # -22 to 22
index = [calendar.month_abbr[i] for i in range(1, 13)] # January to December

# Construct DataFrames
mean_df = pandas.DataFrame(mean_array, columns=columns, index=index)
std_df = pandas.DataFrame(std_array, columns=columns, index=index)

# Save as CSV files
mean_df.to_csv(r"~path/{}_{}_mean_output_1.csv".format(region,name_file), encoding='utf-8-sig')
std_df.to_csv(r"~path/{}_{}_std_output_1.csv".format(region,name_file), encoding='utf-8-sig')