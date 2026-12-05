import csv
from tkinter import filedialog, messagebox
import database

def export_trips_to_csv():
    records = database.get_all_trips()
    if not records:
        messagebox.showwarning("Export Failed", "No trip records available to export.")
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        title="Export Trip Records"
    )
    
    if not file_path:
        return  

    try:
        with open(file_path, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Trip ID", "Driver Body #", "Destination", "Distance (KM)", "Passenger Type", "Fare (PHP)", "Timestamp"])
            for row in records:
                writer.writerow(row)
                
        messagebox.showinfo("Export Successful", f"Trip records successfully exported to:\n{file_path}")
    except Exception as e:
        messagebox.showerror("File Error", f"An error occurred while writing the file:\n{e}")