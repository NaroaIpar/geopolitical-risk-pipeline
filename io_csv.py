# io_csv.py
import csv
import time # Import time to create a unique backup filename


def read_csv_to_dict(file_path):
    """
    Reads a CSV file into a list of dictionaries.
    Example output: [{'pubDate': '...', 'content': '...'}, ...]
    """
    with open(file_path, mode='r', encoding='utf-8', newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        data_list = [row for row in reader]

    return data_list


def write_dict_to_csv(data_list, file_path):
    """
    Saves a list of dictionaries back to a CSV.
    Includes a robust fallback if the file is locked by another program.
    """
    if not data_list:
        print("Warning: No data to write.")
        return
    
    fieldnames = data_list[0].keys()

    try:
        # Try to save it normally
        with open(file_path, mode="w", newline="", encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data_list)
            
    except PermissionError:
        # If the file is locked (e.g., open in Excel), don't crash! Save a backup.
        backup_path = file_path.replace(".csv", f"_backup_{int(time.time())}.csv")
        print(f"\n ERROR: Permission denied for {file_path}")
        print(f" SAVING TO BACKUP INSTEAD: {backup_path}")
        
        with open(backup_path, mode="w", newline="", encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data_list)