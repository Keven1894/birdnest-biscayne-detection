import re
from datetime import datetime

# Function to parse uncircled counts from a report file
def parse_uncircled_counts(file_path):
    counts = {}
    with open(file_path, 'r') as file:
        current_folder = None
        current_location = None
        for line in file:
            # Detect folder and location
            folder_match = re.search(r'Folder: (.+), Location: (.+)', line)
            if folder_match:
                current_folder = folder_match.group(1)
                current_location = folder_match.group(2)
                counts[(current_folder, current_location)] = 0  # Initialize with 0 for uncircled count

            # Detect uncircled counts
            uncircled_match = re.search(r'Uncircled Count: (\d+)', line)
            if uncircled_match:
                counts[(current_folder, current_location)] = int(uncircled_match.group(1))

    return counts

# Function to find differences in uncircled counts between two reports
def find_all_uncircled_differences(counts1, counts2):
    differences = []
    all_keys = set(counts1.keys()).union(set(counts2.keys()))  # Combine keys from both dictionaries
    
    for key in all_keys:
        count1 = counts1.get(key, 0)  # Default to 0 if key is not in counts1
        count2 = counts2.get(key, 0)  # Default to 0 if key is not in counts2
        if count1 != count2:
            differences.append({
                'folder': key[0],
                'location': key[1],
                'report1_uncircled': count1,
                'report2_uncircled': count2
            })
    return differences

# Paths to the report files
report_file_1 = 'countReport_20241028_160041.txt'  # Replace with actual path if needed
report_file_2 = 'countReport_20241028_155123.txt'  # Replace with actual path if needed

# Parse uncircled counts from both reports
counts1 = parse_uncircled_counts(report_file_1)
counts2 = parse_uncircled_counts(report_file_2)

# Find all uncircled differences comprehensively
uncircled_differences = find_all_uncircled_differences(counts1, counts2)

# Calculate the total discrepancy in uncircled counts across all differences
total_discrepancy = sum(abs(diff['report1_uncircled'] - diff['report2_uncircled']) for diff in uncircled_differences)

# Get the current date and time for the filename
current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
output_filename = f"uncircled_differences_report_{current_time}.txt"

# Save the differences to a text file with the timestamped filename
with open(output_filename, "w") as output_file:
    output_file.write(f"Total Uncircled Count Discrepancy: {total_discrepancy}\n\n")
    output_file.write("Folders with differing uncircled counts between the two reports:\n\n")
    for diff in uncircled_differences:
        output_file.write(f"Folder: {diff['folder']}, Location: {diff['location']}\n")
        output_file.write(f"  Report 1 network - Uncircled Count: {diff['report1_uncircled']}\n")
        output_file.write(f"  Report 2 harddrive - Uncircled Count: {diff['report2_uncircled']}\n")
        output_file.write("-" * 40 + "\n")

print(f"Uncircled differences report saved to {output_filename}")
