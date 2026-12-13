#First, I will merge the data sets together under one. This allows for us to only have to call one dataset from now on. Then, I will bin solar longitude in groups by 30 degrees to explore seasonality of the optical depth measurements. Then I will make sure that units are assigned to tau, sol, and ls respectively. 

#Import required libraries
import pandas as pd
import xarray as xr
#pull the previous function tau_data_check that has already gotten the data ready
from Tau_Data_Pull import tau_data_check


def tau_dataset(df_440: pd.DataFrame, df_880: pd.DataFrame) -> xr.Dataset:
    #merge 440 nm and 880 nm tables on sol and return an xarray dataset
    merged = pd.merge(
        df_440,
        df_880,
        on="sol",
        how="outer",
        suffixes=("_440", "_880"),
    ).sort_values("sol")
#condense solar longitude values, taking 440nm value first,then 880nm if the other is not found
    ls_vals = merged["Ls_440"].combine_first(merged["Ls_880"])
#build the xarray dataset in 1D arranged by sol, also list out the units of each 
    ds = xr.Dataset(
        data_vars={
            "tau_440": (
                "sol",
                merged["tau_440"].to_numpy(),
                #1 defeaults to unitless
                {"units": "1"},
            ),
            "tau_440_error": (
                "sol",
                merged["tau_440_error"].to_numpy(),
                {"units": "1"},
            ),
            "tau_880": (
                "sol",
                merged["tau_880"].to_numpy(),
                {"units": "1"},
            ),
            "tau_880_error": (
                "sol",
                merged["tau_880_error"].to_numpy(),
                {"units": "1"},
            ),
            "Ls": (
                "sol",
                ls_vals.to_numpy(),
                {"units": "degrees", "long_name": "Solar longitude"},
            ),
        },
        coords={"sol": merged["sol"].to_numpy()},
    )
    return ds


df_440, df_880 = tau_data_check()
#run the print statements to ensure the values merged and still make sense
print("440nm sol range:", df_440["sol"].min(), "to", df_440["sol"].max())
print("880nm Ls range:", df_880["Ls"].min(), "to", df_880["Ls"].max())
print("Any nulls in tau_440?:", df_440["tau_440"].isna().sum())

ds = tau_dataset(df_440, df_880)


###############################################################################################

def tau_da(df, tau_col, err_col):
    #create an xarray for optical depth with sol and Ls coordinates
    da = xr.DataArray(
#extract the optical depth data values as a 1D array, arrange them by observations or obs
        data=df[tau_col].to_numpy(dtype=float),
        dims=["obs"],
#Assign units to each value
        coords={
            "obs": np.arange(len(df)),
            "sol": ("obs", df["sol"].to_numpy(dtype=float), {"units": "sol"}),
            "Ls": ("obs", df["Ls"].to_numpy(dtype=float), {"units": "degrees"}),
            "tau_error": ("obs", df[err_col].to_numpy(dtype=float), {"units": "1"}),
        },
        #sets the unit for tau as unitless
        attrs={"units": "1"},
    )
    return da

#now write a function to bin by solar longtitude
def bin_tau_by_ls(df, tau_col, err_col, bin_step=30):
    # build Array and compute mean and std across solar longitude bins
    da = tau_da(df, tau_col, err_col)

# 30 degree solar longitude bins from 0 to 360 degrees
    ls_bins = np.arange(0, 360 + bin_step, bin_step)
#create a midpoint so it looks better when plotting
    bin_centers = ls_bins[:-1] + (bin_step / 2)

    # Bin with xarray, being sure to include 0
    binned = da.groupby_bins("Ls", bins=ls_bins, include_lowest=True, right=False)

    #now we compute the mean and the standard deviation per each bin
    mean_da = binned.mean().assign_coords(Ls_bins_center=("Ls_bins", bin_centers))
    std_da = binned.std().assign_coords(Ls_bins_center=("Ls_bins", bin_centers))

    return da, mean_da, std_da

###############################################################################################

#generate Graphs for Optical depth binned by solar longitude

import matplotlib.pyplot as plt
import numpy as np

# make sure bin_tau_by_ls is defined, and call the values
da_440, mean_440, std_440 = bin_tau_by_ls(df_440, "tau_440", "tau_440_error", bin_step=30)
da_880, mean_880, std_880 = bin_tau_by_ls(df_880, "tau_880", "tau_880_error", bin_step=30)

#creates 2 stacked plots, making it easier to visualize and compare between 440nm and 880nm

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)

#Generate 2 graphs to compare tau value to solar longitude, adding error bar to show if certain times have wider variations in those periods, as we do not want just the average
#Error bar shows the standard deviation of the recorded values, where yerr the size of the vertical error bar, and capsize gives a top line to help it stand out visually
ax1.errorbar(
    mean_440["Ls_bins_center"],
    mean_440.values,
    yerr=std_440.values,
    capsize=4,
    color="tab:blue",
)
#set the axis labels and place a grid to better help read the graph
ax1.set_ylabel(r"$\tau_{440}$ (dimensionless)")
ax1.set_title("Mars Curiosity Optical Depth Binned by Solar Longitude ($L_s$)")
ax1.grid(True, alpha=0.3)

# 880 nm panel
ax2.errorbar(
    mean_880["Ls_bins_center"],
    mean_880.values,
    yerr=std_880.values,
    capsize=4,
    color="tab:red",
)
ax2.set_xlabel(r"Solar Longitude $L_s$ (degrees, $30^\circ$ bins)")
ax2.set_ylabel(r"$\tau_{880}$ (dimensionless)")
ax2.grid(True, alpha=0.3)
#prints out the plot
plt.show()

#############################################################################################################

Next, I will examine the optical depth over the time frame of the entire mission, until the Mastcam solar filter got blocked.


#ensure matpltotlib is imported as plt
import matplotlib.pyplot as plt
#generate 2 stacked plots for comparison
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 7), sharex=True, constrained_layout=True)

# 440 nm time series across mission sols, creating small markers for the many time series points
ax1.errorbar(
    da_440["sol"].values,
    da_440.values,
    markersize=2.5, 
    elinewidth=0.6,
    color="tab:blue",
)
#set title and axis labels
ax1.set_ylabel(r"$\tau_{440}$ (dimensionless)")
ax1.set_title("Mars Curiosity Optical Depth Time Series (440 nm vs. 880 nm)")
#make faint background grid for easier reading
ax1.grid(True, alpha=0.3)

# 880 nm time series across mission sols
ax2.errorbar(
    da_880["sol"].values,
    da_880.values,
    markersize=2.5,
    elinewidth=0.6,
    color="tab:red",
)
ax2.set_xlabel("Mission Sol")
ax2.set_ylabel(r"$\tau_{880}$ (dimensionless)")
ax2.grid(True, alpha=0.3)

plt.show()

##########################################################################################################################

#Now, I will generate some 2D xarray plots, but before that, I want to derive the martian year from the solar longitude and sol. This will let us better imagine the seasons as opposed to just knowing seasons based off solar longitude. MY is Mars Year. Additionally, we will compute the mean difference between 440nm and 880nm to see if there is a significant difference in the attenuation among the 2 wavelengths.

import numpy as np
#derive Mars year from the mission sol and solar longitude
sol = np.asarray(ds["sol"].values, dtype=float)
ls = np.mod(np.asarray(ds["Ls"].values, dtype=float), 360.0)
#make sure it is ordered by sol, as we do not want a mismatch
order = np.argsort(sol, kind="mergesort")
#helps sort elements and finds where to pull it later 
inv_order = np.argsort(order)
#make sure the once we hit 360, the year resets and goes up one, rather than going back to the initial year of 31, unwrapping allows us to track the solar longitude across the years, and start at Mars year 31.
ls_unwrap = np.degrees(np.unwrap(np.radians(ls[order])))
#count the Martian year over the time to make a start time
my_sorted = 31 + np.floor((ls_unwrap - 150.7) / 360.0).astype(int)
#add Mars year back into the order
mars_year = my_sorted[inv_order]
#Attach mars_year as a coordinate in the same dimension as sol, making it easier to use later
ds = ds.assign_coords(mars_year=(ds["sol"].dims, mars_year))


##############################################################################################################


import matplotlib.pyplot as plt
import numpy as np
import xarray as xr


def diff_my_ls_grid(ds, step=10.0):

#pull values from the dataset, and find the difference between the taus to find any significant differences between them
    ls = np.mod(ds["Ls"].values.astype(float), 360.0)
    my = ds["mars_year"].values.astype(int)
    diff = ds["tau_440"].values.astype(float) - ds["tau_880"].values.astype(float)
    
#build the 0-360 degree bins again, calculate midpoints, and map the Ls to the bin indices
    edges = np.arange(0.0, 360.0 + step, step)
    centers = 0.5 * (edges[:-1] + edges[1:])
    bin_idx = np.clip(np.digitize(ls, edges, right=False) - 1, 0, len(centers) - 1)
#sort the mars years and make a 2D mars_year and ls bin
    years = np.sort(np.unique(my))
    grid = np.full((len(years), len(centers)), np.nan)
#compute the mean optical depth difference across each observation
    for i, y in enumerate(years):
        for j in range(len(centers)):
            keep = (my == y) & (bin_idx == j) & np.isfinite(diff)
            if np.any(keep):
                grid[i, j] = np.mean(diff[keep])
#generates the the 2d grid
    return xr.DataArray(
        grid,
        dims=("mars_year", "ls_bin"),
        coords={"mars_year": years, "ls_bin": centers},
        name="tau_diff_by_my_ls",
        attrs={"units": "dimensionless"},
    )


# find the 2D grid of mean tau440 - tau880 in 10-degree Ls bins, changing step size changes the bin size

diff_grid = diff_my_ls_grid(ds, step=10.0)

#Use the maximum value within the cells 
max_abs = np.nanmax(np.abs(diff_grid.values))

#create the figure and axis with the constrained layout

fig, ax = plt.subplots(figsize=(9, 4.8), constrained_layout=True)

#for the heatmap, hm, generate the different grid variables, and use the map "RdBu_r", which is a red-blue colored heat map scale with white near 0
hm = ax.pcolormesh(
    diff_grid["ls_bin"].values,
    diff_grid["mars_year"].values,
    diff_grid.values,
    shading="nearest",
    cmap="RdBu_r",
    vmin=-max_abs,
    vmax=max_abs,
)

#add a color bar on the right side and label it
cbar = fig.colorbar(hm, ax=ax)
cbar.set_label(r"Mean $\tau_{440} - \tau_{880}$ (dimensionless)")

#set labels for the axises and a light grid for easier visualization
ax.set_xlabel(r"Solar Longitude $L_s$ Bin (degrees)")
ax.set_ylabel("Mars Year")
ax.set_yticks(diff_grid["mars_year"].values)
ax.set_yticklabels([f" {y}" for y in diff_grid["mars_year"].values])
ax.set_title(r"Gale Crater Mean $\tau_{440} - \tau_{880}$ by Mars Year and $L_s$")

plt.show()


#######################################################################################################

#Next, I will examine the mean optical depth by each wave length per 10 degree bin, this will help us better examine and identify the differences between 440nm and 880nm attenuation by season.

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

#computes the mean optical depth of each wavelength across 10 degree solar bins, change the step size to change the size of the bins
wl_grid = wl_ls_grid(ds, step=10.0)
#create the figure and axis with automatic spacing and the constrained layout
fig, ax = plt.subplots(figsize=(9, 3.6), constrained_layout=True)

#generate the heat map with a yellow and red color scheme
hm = ax.pcolormesh(
    wl_grid["ls_bin"].values,
    np.arange(len(wl_grid["wavelength"])),
    wl_grid.values,
    shading="nearest",
    cmap="YlOrBr",
)
#attach color bar and label it
cbar = fig.colorbar(hm, ax=ax)
cbar.set_label(r"Mean $\tau$ (dimensionless)")

#label axes and map the y axis to the tau values, then add a grid to make it look visually better
ax.set_xlabel(r"Solar Longitude $L_s$ Bin Center (degrees)")
ax.set_ylabel("Wavelength")
ax.set_yticks(np.arange(len(wl_grid["wavelength"])))
ax.set_yticklabels(wl_grid["wavelength"].values)
ax.grid(True, alpha=0.2, linestyle="--")
ax.set_title(r"Gale Crater Mean Optical Depth by Wavelength and $L_s$")

#show the plot
plt.show()

#################################################################################








