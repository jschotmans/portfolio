#!/usr/bin/env


#------------------------------------------------------
# Function to format worldwide geographical coordinates
#------------------------------------------------------

def coordinate_formatter(val, pos_char, neg_char):
    if val > 0:
        return f"{abs(val)}°{pos_char}"
    elif val < 0:
        return f"{abs(val)}°{neg_char}"
    else:
        return "0°"


if __name__ == '__main__':
    formatted_lat = coordinate_formatter(55.95, 'N', 'S')
    formatted_lon = coordinate_formatter(3.18, 'E', 'W')