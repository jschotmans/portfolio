#!/usr/bin/env

#------------------------------------------------------------------------------
# Geocoding function to retrieve geographical coordinates based on place name
#------------------------------------------------------------------------------

import time
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError


# Initialize Nominatim API 
geolocator = Nominatim(user_agent="MeteoDataPipeline_PortfolioProject_v1")

def get_coordinates(location_name, retries=3):
    """
    Converts a place name to LON LAT coordinates with retry logic.
    param location_name: The string to search for.
    param retries: Number of times to retry if the service is busy/times out.
    return: a tuple: (latitude, longitude)
    """
    for attempt in range(retries):
        try:
            # timeout=10 gives the server more time to respond (default is 1s)
            location = geolocator.geocode(location_name, timeout=10)

            if location is not None:
                return (location.latitude, location.longitude)
            
            # If location is None, the name is likely wrong. 
            # We raise this OUTSIDE the try/except block to handle it immediately.
            break # Exit loop to trigger the ValueError below


        except (GeocoderTimedOut, GeocoderServiceError) as e:
            # If we hit a timeout or service error, wait and try again
            if attempt < retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff (1s, 2s, 4s...)
                print(f"Service issue: {e}. Retrying in {wait_time}s... (Attempt {attempt+1}//{retries})")
                time.sleep(wait_time)
            else:
                # when last attempt failed
                raise RuntimeError(f"Geocoding service failed after {retries} attempts: {e}")
                
        except Exception as e:
            # Catch unexpected errors (like network being completely down)
            raise RuntimeError(f"An unexpected error occurred: {e}")

     # If the service works but finds nothing, don't retry.
    raise ValueError("Location not found. Please check the spelling of your location name.")



if __name__ == '__main__':
    place = "Antwerp"
    coordinates = get_coordinates(place)




