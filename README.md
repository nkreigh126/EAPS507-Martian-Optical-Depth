# EAPS507-Martian-Optical-Depth

Question & Data
From the data provided by the NASA Planetary Data System Curiosity rover mission, I will investigate how the Martian atmosphere optical depth changes seasonally across solar longitude within Gale Crater over the mission, and how it compares at the wavelengths of 440nm and 880nm. Tracking the seasonal patterns and wavelength differences will be instrumental for future missions on Mars that may rely heavily on available solar energy and potentially be degraded by seasonal variations. 

The data set is provided by NASA Planetary Data System (PDS) archive and contains observations from the Mars Curiosity mission in the Gale Crater. The data recording began soon after Curiosity landed on August 2012, or in martian days for the mission Sol 33. It lasted until September 19, 2023, (Sol 3953) when a filter wheel got stuck and blocked access to the solar filter on its Mastcam that was able to record optical depth. The data set contains a product ID for each observation, sols, which are singular days on Mars, solar longitude (Ls), which are the degrees in which the Martian season cycle is tracked around the sun, and tau, which is a unitless measure that represents the attenuation or extinction of wavelengths, also known as optical depth. For this data, tau is measured in 440nm and 880nm, which represents blue visible light and near infrared. Curiosity covered about 30km within the Gale Crater, due to that, I treated the spatial coverage as a point based location rather than span it over the short distance. 

Additionally research has been done and can be found here:

Lemmon,M.T. et al. (2024). The Mars Science Laboratory Record of Optical Depth Measurements via Solar Imaging, NASA Planetary Data System, https://doi.org/10.17189/fjh0-2978

NASA PDS information can be pulled from:
https://atmos.nmsu.edu/PDS/review/PDS4/msl_mmm_tau_bundle/data_derived/


Use: Mars Optical Depth Final Project.ipynb is intended to be run sequentially, top to bottom. Required libraries are imported before there use in required in each cell, but see the enviornment.yml to verify the terminal is set up beforehand, and to know each version of the libraries used. Files are intended to be stored and opened in Jupyter Notebook, but can also be manipulated and viewed in VS Code and other editors capable of using ipynb files. 