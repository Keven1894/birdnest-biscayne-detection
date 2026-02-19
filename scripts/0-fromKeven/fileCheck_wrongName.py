import os
import re
from datetime import datetime

# Function to find image files that do not match specified naming or extension criteria in a directory
def find_non_matching_files_in_dir(directory):
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff'}
    non_matching_files = []

    for f in os.listdir(directory):
        if os.path.isfile(os.path.join(directory, f)):
            file_extension = os.path.splitext(f)[1].lower()
            filename_lower = f.lower()

            # Check if the filename meets the criteria
            if not (('_bisc_' in filename_lower and '_birdflight_' in filename_lower) or 
                    '_bisc_' in filename_lower or 
                    '_birdflight_' in filename_lower) or file_extension not in valid_extensions:
                non_matching_files.append(f)

    return non_matching_files

# Function to check if the folder name matches the required format (YYYYMMDD_BISC_BirdFlight)
def is_valid_folder(folder_name):
    # Regex pattern to match folder names like YYYYMMDD_BISC_BirdFlight
    pattern = r'^\d{8}_BISC_BirdFlight$'
    return re.match(pattern, folder_name) is not None

# Function to write the report to a txt file
def write_report_to_file(report, base_dir):
    # Get the current date and time for the filename
    current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"non_matching_files_report_{current_time}.txt"
    file_path = os.path.join(base_dir, filename)

    with open(file_path, 'w') as file:
        file.write("Non-matching files in 'circled' folders:\n\n")
        for entry in report['circled']:
            file.write(f"Folder: {entry['folder']}, Location: {entry['location']}\n")
            for non_matching_file in entry['non_matching_files']:
                file.write(f"    {non_matching_file}\n")
            file.write("-" * 40 + "\n")

        file.write("\nNon-matching files in 'uncircled' folders:\n\n")
        for entry in report['uncircled']:
            file.write(f"Folder: {entry['folder']}, Location: {entry['location']}\n")
            for non_matching_file in entry['non_matching_files']:
                file.write(f"    {non_matching_file}\n")
            file.write("-" * 40 + "\n")

    print(f"Report of non-matching files written to: {file_path}")

# Main function to process folders
def process_bird_flight_data(base_path):
    report = {'circled': [], 'uncircled': []}

    # Loop through the folders in the main directory
    for main_folder in ['Images']:
        main_folder_path = os.path.join(base_path, main_folder)

        # Loop through year folders
        for year_folder in os.listdir(main_folder_path):
            year_folder_path = os.path.join(main_folder_path, year_folder)

            if os.path.isdir(year_folder_path):
                # Loop through date_location_BIRDFlight folders
                for bird_flight_folder in os.listdir(year_folder_path):
                    bird_flight_path = os.path.join(year_folder_path, bird_flight_folder)
                    # Check if folder name matches the expected format
                    if is_valid_folder(bird_flight_folder):
                        
                        # Loop through location folders (e.g., ARKE, JOLA, etc.)
                        for location_folder in os.listdir(bird_flight_path):
                            location_path = os.path.join(bird_flight_path, location_folder)

                            if os.path.isdir(location_path):
                                print(f"Processing: {location_folder} in {bird_flight_folder}")

                                # Check circled folder for non-matching files
                                circled_path = os.path.join(location_path, 'circled')
                                non_matching_circled = find_non_matching_files_in_dir(circled_path) if os.path.exists(circled_path) else []
                                if non_matching_circled:
                                    report['circled'].append({
                                        'folder': bird_flight_folder,
                                        'location': location_folder,
                                        'non_matching_files': non_matching_circled
                                    })

                                # Check uncircled folder for non-matching files
                                uncircled_path = os.path.join(location_path, 'uncircled')
                                non_matching_uncircled = find_non_matching_files_in_dir(uncircled_path) if os.path.exists(uncircled_path) else []
                                if non_matching_uncircled:
                                    report['uncircled'].append({
                                        'folder': bird_flight_folder,
                                        'location': location_folder,
                                        'non_matching_files': non_matching_uncircled
                                    })

    return report

# Define the base path for your project
base_path = r'\\dpantherfi03.ad.fiu.edu\data1-projects\2024\Coloniel_bird_Computer_vision\3-Data'

# Get the current script's directory to store the report in the same folder
script_dir = os.path.dirname(os.path.abspath(__file__))

# Process the data and get the report
report = process_bird_flight_data(base_path)

# Write the report to a file
write_report_to_file(report, script_dir)

# Print the results
print("\nNon-matching files found in 'circled' folders:")
for entry in report['circled']:
    print(f"Folder: {entry['folder']}, Location: {entry['location']}")
    for non_matching_file in entry['non_matching_files']:
        print(f"    {non_matching_file}")
    print("-" * 40)

print("\nNon-matching files found in 'uncircled' folders:")
for entry in report['uncircled']:
    print(f"Folder: {entry['folder']}, Location: {entry['location']}")
    for non_matching_file in entry['non_matching_files']:
        print(f"    {non_matching_file}")
    print("-" * 40)
