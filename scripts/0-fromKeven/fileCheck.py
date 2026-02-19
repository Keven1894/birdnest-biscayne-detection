import os
import re
from datetime import datetime

# Function to count image files with specific extensions and flexible pattern matching
def count_image_files_in_dir(directory):
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff'}  # Add any additional image file extensions here
    return len([f for f in os.listdir(directory)
                if os.path.isfile(os.path.join(directory, f)) 
                and (('_bisc_' in f.lower() and '_birdflight_' in f.lower())  # Both _bisc_ and _birdflight_ present
                     or '_bisc_' in f.lower()  # Either _bisc_ alone
                     or '_birdflight_' in f.lower())  # Or _birdflight_ alone
                and os.path.splitext(f)[1].lower() in valid_extensions])

# Function to check if the folder name matches the required format (YYYYMMDD_BISC_BirdFlight)
def is_valid_folder(folder_name):
    # Regex pattern to match folder names like YYYYMMDD_BISC_BirdFlight
    pattern = r'^\d{8}_BISC_BirdFlight$'
    return re.match(pattern, folder_name) is not None

# Function to write the report to a txt file
def write_report_to_file(report, base_dir):
    # Get the current date and time for the filename
    current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"countReport_{current_time}.txt"
    file_path = os.path.join(base_dir, filename)

    with open(file_path, 'w') as file:
        for entry in report:
            file.write(f"Folder: {entry['folder']}, Location: {entry['location']}\n")
            file.write(f"  Circled Count: {entry['circled_count']}\n")
            file.write(f"  Train Count: {entry['train_count']}\n")
            file.write(f"  Circled-Train Match: {entry['circled_train_match']}\n")
            file.write(f"  Uncircled Count: {entry['uncircled_count']}\n")
            file.write(f"  Uncircled Match: {entry['uncircled_match']}\n")
            file.write("-" * 40 + "\n")

    print(f"Report written to: {file_path}")

# Main function to process folders
def process_bird_flight_data(base_path):
    summary_report = []

    # Loop through the folders in Completed and Completed_old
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

                                # Check circled folder
                                circled_path = os.path.join(location_path, 'circled')
                                num_circled = count_image_files_in_dir(circled_path) if os.path.exists(circled_path) else 0

                                # Check train folder (annotations)
                                train_path = os.path.join(location_path, 'train')
                                num_train = count_image_files_in_dir(train_path) if os.path.exists(train_path) else 0

                                # Check uncircled folder
                                uncircled_path = os.path.join(location_path, 'uncircled')
                                num_uncircled = count_image_files_in_dir(uncircled_path) if os.path.exists(uncircled_path) else 0

                                # Check if counts match
                                circled_train_match = num_circled == num_train
                                uncircled_match = num_circled == num_uncircled

                                # Append the results to the summary report
                                summary_report.append({
                                    'folder': bird_flight_folder,
                                    'location': location_folder,
                                    'circled_count': num_circled,
                                    'train_count': num_train,
                                    'circled_train_match': circled_train_match,
                                    'uncircled_count': num_uncircled,
                                    'uncircled_match': uncircled_match
                                })

    return summary_report

# Define the base path for your project
base_path = r'\\dpantherfi03.ad.fiu.edu\data1-projects\2024\Coloniel_bird_Computer_vision\3-Data\filecheck_10222024'

# Get the current script's directory to store the report in the same folder
script_dir = os.path.dirname(os.path.abspath(__file__))

# Process the data and get the report
report = process_bird_flight_data(base_path)

# Write the report to a file
write_report_to_file(report, script_dir)

# Print the results
for entry in report:
    print(f"Folder: {entry['folder']}, Location: {entry['location']}")
    print(f"  Circled Count: {entry['circled_count']}")
    print(f"  Train Count: {entry['train_count']}")
    print(f"  Circled-Train Match: {entry['circled_train_match']}")
    print(f"  Uncircled Count: {entry['uncircled_count']}")
    print(f"  Uncircled Match: {entry['uncircled_match']}")
    print("-" * 40)
