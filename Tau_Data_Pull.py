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
            print("shape:", df.shape)
            print("Columns:",list(df.columns))
            print(df.head())
            df.info()
    return df_440, df_880

df_440, df_880 = tau_data_check()

if __name__ == "__main__":
    tau_data_check(quiet=True)



    ####################

#The function that paired and binned the data from the 2 different sets, to use for later. 

import numpy as np
import pandas as pd
import xarray as xr


def pair_and_bin_tau(
    df_440: pd.DataFrame,
    df_880: pd.DataFrame,
    sol_decimals: int = 2,
    bin_step: int = 30,
    verbose: bool = True,
):
    """Pair 440 nm and 880 nm tau observations, build an xarray Dataset, and bin by Ls."""
    # 1. Pair observations cleanly (adjust tolerance/rounding if needed for your CSVs)
    d440 = df_440.copy()
    d880 = df_880.copy()
    d440["sol_key"] = d440["sol"].round(sol_decimals)
    d880["sol_key"] = d880["sol"].round(sol_decimals)

    paired = pd.merge(
        d440,
        d880,
        on="sol_key",
        how="inner",
        suffixes=("_440", "_880"),
    )
    if paired.empty:
        raise ValueError("No matching observations found between df_440 and df_880.")

    # Use available Ls and mean sol for the paired observation
    ls_paired = paired["Ls_440"].combine_first(paired["Ls_880"]).to_numpy(dtype=float)
    sol_paired = paired[["sol_440", "sol_880"]].mean(axis=1).to_numpy(dtype=float)

    tau440_vals = paired["tau_440"].to_numpy(dtype=float)
    tau880_vals = paired["tau_880"].to_numpy(dtype=float)

    # Mask invalid or zero/negative tau_880 before dividing
    valid_ratio_mask = np.isfinite(tau440_vals) & np.isfinite(tau880_vals) & (tau880_vals > 0)
    ratio_vals = np.where(valid_ratio_mask, tau440_vals / tau880_vals, np.nan)
    diff_vals = tau440_vals - tau880_vals

    # 2. Build an xarray Dataset
    ds_paired = xr.Dataset(
        data_vars={
            "tau_440": ("obs", tau440_vals, {"units": "1", "long_name": "Optical depth at 440 nm"}),
            "tau_880": ("obs", tau880_vals, {"units": "1", "long_name": "Optical depth at 880 nm"}),
            "tau_diff": ("obs", diff_vals, {"units": "1", "long_name": "Optical depth difference (tau_440 - tau_880)"}),
            "tau_ratio": ("obs", ratio_vals, {"units": "1", "long_name": "Optical depth ratio (tau_440 / tau_880)"}),
        },
        coords={
            "obs": np.arange(len(paired)),
            "sol": ("obs", sol_paired, {"units": "sol"}),
            "Ls": ("obs", ls_paired, {"units": "degrees"}),
        },
    )

    # 3. Bin by solar longitude
    ls_bins = np.arange(0, 360 + bin_step, bin_step)
    bin_centers = ls_bins[:-1] + (bin_step / 2)

    diff_binned = ds_paired["tau_diff"].groupby_bins("Ls", bins=ls_bins, include_lowest=True, right=False)
    ratio_binned = ds_paired["tau_ratio"].groupby_bins("Ls", bins=ls_bins, include_lowest=True, right=False)

    binned_ds = xr.Dataset(
        data_vars={
            "tau_diff_mean": diff_binned.mean(),
            "tau_diff_median": diff_binned.median(),
            "tau_ratio_mean": ratio_binned.mean(),
            "tau_ratio_median": ratio_binned.median(),
        },
        coords={
            "Ls_bin_center": ("Ls_bins", bin_centers, {"units": "degrees"}),
        },
    )

    if verbose:
        print("Paired observations count:", ds_paired.sizes["obs"])
        print("Mean difference (tau_440 - tau_880) by Ls bin:\n", np.round(binned_ds["tau_diff_mean"].values, 4))
        print("Median ratio (tau_440 / tau_880) by Ls bin:\n", np.round(binned_ds["tau_ratio_median"].values, 4))

    return ds_paired, binned_ds