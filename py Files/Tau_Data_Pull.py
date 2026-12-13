#this imports Pandpas as 'pd', making it easier to call later

import pandas as pd

#Defines the function "tau_data_check"
def tau_data_check(quiet: bool = False):

    #the .csv files do not contain labels for the columns of data, so I need to put them in by defining the rows as a list
    #sets column names, product_id is the observation ID, sol is solar day, Ls is Solar Longitude, and tau is the wavelength at 440 or 880nm.
    cols_440 = ["product_id", "sol", "Ls", "tau_440", "tau_440_error"]
    cols_880 = ["product_id", "sol", "Ls", "tau_880", "tau_880_error"]

    
 #loads each wavelength into a dataframe, utilizing pandas to load the .csv into a dataframe. Also sets the cols we made to be the names of the columns
    df_440 = pd.read_csv("msl_tau_440.csv", names=cols_440)
    df_880 = pd.read_csv("msl_tau_880.csv", names=cols_880)
    
#I define a true or false boolean condition called 'quiet'. If i want to check and make sure the data is clean, I can set it to true. Otherwise, to avoid a wall of text being output, I can leave it false.
    if quiet: 
#for the dataframes for 440nm and 880nm, it prints out the head for the, columns, shape, and info for the columns    
        for tau, df in [("440nm", df_440),("880nm", df_880)]:
#
            print("shape:", df.shape)
            print("Columns:",list(df.columns))
            print(df.head())
            df.info()
    return df_440, df_880

df_440, df_880 = tau_data_check()

if __name__ == "__main__":
    tau_data_check(quiet=True)



    ###############################################

    #ensure all libraries are in place
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr


def wl_ls_grid(ds, step=30.0):
    # validate required optical depth variables, Ls, and bin step, otherwise raise error
    if "tau_440" not in ds or "tau_880" not in ds:
        raise KeyError("need 'tau_440' and 'tau_880' in ds")
    if "Ls" not in ds.coords and "Ls" not in ds:
        raise KeyError("need 'Ls' on ds")
    if step <= 0 or 360.0 % step != 0:
        raise ValueError("step needs to divide 360 evenly")
#map the solar longtitude into bins, add midpoints for graphing
    ls = np.mod(ds["Ls"].values.astype(float), 360.0)
    edges = np.arange(0.0, 360.0 + step, step)
    centers = 0.5 * (edges[:-1] + edges[1:])
    bin_idx = np.clip(np.digitize(ls, edges, right=False) - 1, 0, len(centers) - 1)
#get the wavelength lavels and optical depth arrays, and make a 2D grid
    wls = ["440nm", "880nm"]
    cols = [ds["tau_440"].values.astype(float), ds["tau_880"].values.astype(float)]
    grid = np.full((len(wls), len(centers)), np.nan)
#compute the mean finite optical depth values for each wavelength and solar longitude bins, the np.any makes it so if something comes up empty for some reason, it leaves it blank
    for i, vals in enumerate(cols):
        for j in range(len(centers)):
            keep = (bin_idx == j) & np.isfinite(vals)
            if np.any(keep):
                grid[i, j] = np.mean(vals[keep])
#returns the bin average as a labeled array
    return xr.DataArray(
        grid,
        dims=("wavelength", "ls_bin"),
        coords={"wavelength": wls, "ls_bin": centers},
        name="tau_by_wl_ls",
        attrs={"units": "dimensionless"},
    )