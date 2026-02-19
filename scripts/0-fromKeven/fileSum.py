import os
import re

# Function to extract and sum counts from the report file and log unmatched cases
def summarize_report(file_path):
    total_circled = 0
    total_train = 0
    total_uncircled = 0
    unmatched_entries = []  # List to store entries with unmatched counts

    with open(file_path, 'r') as file:
        current_folder = None
        current_location = None
        circled_count = 0
        uncircled_count = 0

        for line in file:
            # Detect folder and location headers
            folder_match = re.search(r'Folder: (.+), Location: (.+)', line)
            if folder_match:
                # If we are switching to a new folder, check if the previous folder had a mismatch
                if current_folder and circled_count != uncircled_count:
                    unmatched_entries.append((current_folder, current_location, circled_count, uncircled_count))

                # Update the current folder and location
                current_folder = folder_match.group(1)
                current_location = folder_match.group(2)
                circled_count = 0
                uncircled_count = 0

            # Extract the counts using regex
            circled_match = re.search(r'Circled Count: (\d+)', line)
            train_match = re.search(r'Train Count: (\d+)', line)
            uncircled_match = re.search(r'Uncircled Count: (\d+)', line)

            if circled_match:
                circled_count = int(circled_match.group(1))
                total_circled += circled_count
            if train_match:
                train_value = int(train_match.group(1))
                total_train += train_value
            if uncircled_match:
                uncircled_count = int(uncircled_match.group(1))
                total_uncircled += uncircled_count

        # Check the last folder after the loop
        if current_folder and circled_count != uncircled_count:
            unmatched_entries.append((current_folder, current_location, circled_count, uncircled_count))

    # Print only unmatched entries
    print("\nFolders with unmatched Circled and Uncircled counts:")
    for folder, location, circled, uncircled in unmatched_entries:
        print(f"Folder: {folder}, Location: {location}")
        print(f"  Circled Count: {circled}")
        print(f"  Uncircled Count: {uncircled}")
        print("-" * 40)

    return total_circled, total_train, total_uncircled, unmatched_entries

# Main function to process the report file and save summary
def process_report_file(report_file_path):
    if not os.path.exists(report_file_path):
        print(f"File not found: {report_file_path}")
        return

    # Summarize the report
    total_circled, total_train, total_uncircled, unmatched_entries = summarize_report(report_file_path)

    # Display the totals
    print(f"\nFinal Summary:")
    print(f"Total Circled Count: {total_circled}")
    print(f"Total Train Count: {total_train}")
    print(f"Total Uncircled Count: {total_uncircled}")

    # Create the summary file name by adding _summary.txt
    report_base_name = os.path.splitext(report_file_path)[0]
    summary_file_path = report_base_name + "_summary.txt"
    unmatched_file_path = report_base_name + "_unmatched.txt"

    # Write the summary to the summary file
    with open(summary_file_path, 'w') as summary_file:
        summary_file.write(f"Total Circled Count: {total_circled}\n")
        summary_file.write(f"Total Train Count: {total_train}\n")
        summary_file.write(f"Total Uncircled Count: {total_uncircled}\n")

    # Write unmatched entries to the unmatched file
    with open(unmatched_file_path, 'w') as unmatched_file:
        unmatched_file.write("Folders with unmatched Circled and Uncircled counts:\n\n")
        for folder, location, circled, uncircled in unmatched_entries:
            unmatched_file.write(f"Folder: {folder}, Location: {location}\n")
            unmatched_file.write(f"  Circled Count: {circled}\n")
            unmatched_file.write(f"  Uncircled Count: {uncircled}\n")
            unmatched_file.write("-" * 40 + "\n")

    print(f"Summary report saved to: {summary_file_path}")
    print(f"Unmatched entries report saved to: {unmatched_file_path}")

# Define the path to the generated report file
report_file_path = r'countReport_20241029_171408.txt'  # Replace with your actual report file name

# Process the report file to get the totals and save the summary
process_report_file(report_file_path)
