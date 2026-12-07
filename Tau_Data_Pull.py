import pandas as pd

def tau_data_check():

    #the .csv files do not contain labels for the columns of data, that is found within !!!!!!!!!!!!!!!!!!!!!!! ##############
    #sets column names, product_id is the observation ID, sol is solar day, Ls is Solar Longitude, and tau is the wavelength at 440 or 880nm.
    cols_440 = ["product_id", "sol", "Ls", "tau_440", "tau_440_error"]
    cols_880 = ["product_id", "sol", "Ls", "tau_880", "tau_880_error"]

    
 #sets the dataframe to variables for 440nm and 880nm respectively, utilizing pandas to load the .csv into a dataframe. Also sets the cols we made to be the names of the columns
    df_440 = pd.read_csv("msl_tau_440.csv", names=cols_440)
    df_880 = pd.read_csv("msl_tau_880.csv", names=cols_880)
#for the dataframes for 440nm and 880nm, it prints out the head, columns, shape, and info for the columns
    for tau, df in [("440nm", df_440),("880nm", df_880)]:
        print("shape:", df.shape)
        print("Columns:",list(df.columns))
        print(df.head())
        df.info()
        print()
    return df_440, df_880

df_440, df_880 = tau_data_check()