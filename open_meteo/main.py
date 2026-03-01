#!/usr/bin/env

# --- Custom Imports ---
from open_meteo_data.processor import processor
from open_meteo_data.input_data import locations



#------MAIN execution--------#

if __name__ == '__main__':
    processor(locations=locations)


   #to do: 
    # build try-except blocks in class methods
    # create readme
    # automatic testing via pytest library
    # automatic testing on GitHub

