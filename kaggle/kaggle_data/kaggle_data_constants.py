# --- CONSTANTS / DATA OPTIONS ---
STATES = [
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut", 
    "Delaware", "Florida", "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", 
    "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan", 
    "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire", 
    "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota", "Ohio", 
    "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota", 
    "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington", "West Virginia", 
    "Wisconsin", "Wyoming"
]

states_with_no_transportation_sector = [
     'Alabama', 'Alaska', 'Delaware', 'Hawaii', 
    'Idaho', 'Kansas', 'Kentucky', 'Maine', 'Mississippi',
    'Montana', 'Nebraska', 'New Hampshire', 'New Mexico', 'North Dakota',
    'Oklahoma', 'South Carolina', 'South Dakota', 'Vermont', 'Wyoming'
]

SECTORS = ['residential', 'commercial', 'transportation', 'industrial']
SECTORS_no_transportation = ['residential', 'commercial', 'industrial']
YEARS = list(range(2001, 2023))