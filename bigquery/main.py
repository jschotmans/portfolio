#!/usr/bin/env

# --- Custom Imports ---
from bigquery.google_bigquery_data.processor import processor
from bigquery.input_data import locations



#------MAIN execution--------

if __name__ == '__main__':

    processor(locations=locations)

