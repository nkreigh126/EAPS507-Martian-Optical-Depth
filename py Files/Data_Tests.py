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
#prints the dataframe shape, list of columns ids, types, null values, and the first 5 entries in the dataset
            print(df.head())
            df.info()
#ends the function and sends both dataframes to wherever the function was called
    return df_440, df_880
#calls the function immediately so we can see the results and ensure the dataframe is being read correctly
df_440, df_880 = tau_data_check()
#it only prints out the results when we run the above line, otherwise, it remains quiet when we call the function for use later.
if __name__ == "__main__":
    tau_data_check(quiet=True)


    #######################################################
    

def check_tau_dfs(df_440, df_880):
    df_440 = df_440.copy()
    df_880 = df_880.copy()
#run columns for
    cols_440 = ["product_id", "sol", "Ls", "tau_440", "tau_440_error"]
    cols_880 = ["product_id", "sol", "Ls", "tau_880", "tau_880_error"]

#set the values we care to check into columns
    num_cols_440 = ["sol", "Ls", "tau_440", "tau_440_error"]
    num_cols_880 = ["sol", "Ls", "tau_880", "tau_880_error"]

    df_440.columns = cols_440
    df_880.columns = cols_880

#First, this will count and see if any columns are missing values using .isna, which returns true if data is missing
    print("Missing values 440nm")
    print(df_440.isna().sum())

    print("Missing values 880nm")
    print(df_880.isna().sum())

#Seeing no missing values, we need to insure the values makes sense
    for col in num_cols_440:
        df_440[col] = pd.to_numeric(df_440[col], errors="coerce")

    for col in num_cols_880:
        df_880[col] = pd.to_numeric(df_880[col], errors="coerce")

#check 440nm, and see that all the values in there make sense and are within acceptable thresholds
    print("440 nm Check")
#check how many rows are still in the dataset
    print("Remaining rows:", len(df_440))
    print("Remaining missing values:\n", df_440.isna().sum())
    for col in num_cols_440:
        print(f"  {col}: min={df_440[col].min()}, max={df_440[col].max()}")


#run assertions for all values to acceptable thresholds. they will turn up as invalid if they are outside the ranges
    if not (df_440["sol"] > 0).all():
        raise ValueError("440 nm: found sol <= 0")
    if not ((df_440["Ls"] > 0) & (df_440["Ls"] < 360)).all():
        raise ValueError("440 nm: found Ls out of (0, 360)")
    if not (df_440["tau_440"] > 0).all():
        raise ValueError("440 nm: found tau_440 <= 0")
    if not (df_440["tau_440_error"].isna() | ((df_440["tau_440_error"] >= 0) & (df_440["tau_440_error"] < df_440["tau_440"]))
    ).all():
        raise ValueError("440 nm: invalid tau_440_error")
    print("440 nm assertions passed\n")

#check 880nm, repeat of 440nm
    print("880 nm Check")
    print("Remaining rows:", len(df_880))
    print("Remaining missing values:\n", df_880.isna().sum())
    for col in num_cols_880:
        print(f"  {col}: min={df_880[col].min()}, max={df_880[col].max()}")

    if not (df_880["sol"] > 0).all():
        raise ValueError("880 nm: found sol <= 0")
    if not ((df_880["Ls"] > 0) & (df_880["Ls"] < 360)).all():
        raise ValueError("880 nm: found Ls out of (0, 360)")
    if not (df_880["tau_880"] > 0).all():
        raise ValueError("880 nm: found tau_880 <= 0")
    if not (df_880["tau_880_error"].isna() | ((df_880["tau_880_error"] >= 0) & (df_880["tau_880_error"] < df_880["tau_880"]))
    ).all():
        raise ValueError("880 nm: invalid tau_880_error")
    print("880 nm assertions passed")
    return df_440, df_880

check_tau_dfs(df_440, df_880)



###############################################

import numpy as np
import pandas as pd
import pytest

def test_tau_values():
    #verify check_tau_dfs raises ValueError when optical depth is negative.
    bad_df_440 = pd.DataFrame({
        "product_id": ["p1", "p2", "p3"],
        "sol": [100.0, 101.0, 102.0],
        "Ls": [45.0, 46.0, 47.0],
        "tau_440": [0.42, -0.05, 0.51],  # invalid negative optical depth
        "tau_440_error": [0.02, 0.02, 0.02],
    })
    valid_df_880 = pd.DataFrame({
        "product_id": ["p1", "p2", "p3"],
        "sol": [100.0, 101.0, 102.0],
        "Ls": [45.0, 46.0, 47.0],
        "tau_880": [0.30, 0.32, 0.35],
        "tau_880_error": [0.01, 0.01, 0.01],
    })

    with pytest.raises(ValueError, match="tau_440") as exc_info:
        check_tau_dfs(bad_df_440, valid_df_880)

    assert str(exc_info.value)
    print(f"Passed: raised {exc_info.type.__name__} -> {exc_info.value}")


test_tau_values()

##################################################
















