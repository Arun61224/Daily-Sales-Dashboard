import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
from pandastable import Table

def process_amazon_data(file_path):
    """Data processing logic for Amazon files."""
    try:
        df = pd.read_csv(file_path)
        df = df[df['Location'] != 'XIGJ']
        df = df[df['Customer Shipments'].astype(str) != '0']
        df['Customer Shipments'] = pd.to_numeric(df['Customer Shipments'], errors='coerce').abs()
        df.dropna(subset=['Customer Shipments'], inplace=True)
        
        # Summarize data by date and product
        summarized_df = df.groupby(['Date', 'MSKU'])['Customer Shipments'].sum().reset_index()
        return summarized_df
    except Exception as e:
        messagebox.showerror("Error", f"Error in Amazon file processing: {e}")
        return None

def process_flipkart_data(file_path):
    """Data processing logic for Flipkart files."""
    try:
        df = pd.read_excel(file_path) if file_path.endswith('.xlsx') else pd.read_csv(file_path)
        df = df[df['Fulfillment Type'] == 'FBF']
        df = df[df['Location Id'] != "LOCc908d45720354f0a98df965f05023448"]
        df = df[df['Gross Units'] != 0]
        
        # Summarize data by date and product
        summarized_df = df.groupby(['Order Date', 'SKU ID'])['Gross Units'].sum().reset_index()
        return summarized_df
    except Exception as e:
        messagebox.showerror("Error", f"Error in Flipkart file processing: {e}")
        return None

def process_unicommerce_data(file_path):
    """Data processing logic for Unicommerce files."""
    try:
        df = pd.read_csv(file_path)
        # 'Status' and 'Shipment' columns removed from the required list
        # Now including 'Channel'
        required_columns = ['Created', 'Channel', 'Item Type SKUs']
        if not all(col in df.columns for col in required_columns):
            messagebox.showerror("Error", "The Unicommerce file does not contain all required columns.")
            return None
        
        # Un-stacking the SKUs and adding a 'qty' column with value 1
        df['Item Type SKUs'] = df['Item Type SKUs'].str.split(',')
        df = df.explode('Item Type SKUs')
        df['Item Type SKUs'] = df['Item Type SKUs'].str.strip()
        df['qty'] = 1
        
        # Convert 'Created' to datetime and format it as mm/dd/yyyy
        df['Created'] = pd.to_datetime(df['Created'], errors='coerce').dt.strftime('%m/%d/%Y')
        
        # Summarize data by 'Created', 'Channel', and 'Item Type SKUs'
        summarized_df = df.groupby(['Created', 'Channel', 'Item Type SKUs'])['qty'].sum().reset_index()
        
        return summarized_df
    except Exception as e:
        messagebox.showerror("Error", f"Error in Unicommerce file processing: {e}")
        return None

def show_output_window(df, file_name):
    """Displays the processed data and provides a download button."""
    if df is None:
        return

    output_window = tk.Toplevel(root)
    output_window.title("Processed Data Output")
    output_window.geometry("800x600")
    # Apply dark theme to the output window
    output_window.configure(bg='#2B2B2B')

    frame = tk.Frame(output_window, bg='#2B2B2B')
    frame.pack(fill='both', expand=True)

    # DataFrame's Table styling
    table = Table(frame, dataframe=df, showtoolbar=False, showstatusbar=True)
    table.show()
    # To apply dark theme to the table, you would need to modify its properties.
    # The 'pandastable' library requires specific style changes which aren't part of basic ttk.

    # Button style for download button
    style = ttk.Style()
    style.configure(
        'Dark.TButton',
        font=('Helvetica', 12),
        background='#4E4E4E',
        foreground='white'
    )
    style.map(
        'Dark.TButton',
        background=[('active', '#6E6E6E')]
    )

    def download_file():
        save_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile=file_name
        )
        if save_path:
            df.to_csv(save_path, index=False)
            messagebox.showinfo("Success", f"File saved successfully at:\n{save_path}")

    # Download button
    download_button = ttk.Button(
        output_window,
        text="Download Output Data",
        command=download_file,
        style='Dark.TButton'
    )
    download_button.pack(pady=10)

def handle_button_click(platform):
    """Handles each button click."""
    if platform == "Amazon":
        file_path = filedialog.askopenfilename(title="Upload Amazon File", filetypes=[("CSV files", "*.csv")])
        if file_path:
            processed_df = process_amazon_data(file_path)
            show_output_window(processed_df, "amazon_output.csv")
    elif platform == "Flipkart":
        file_path = filedialog.askopenfilename(title="Upload Flipkart File", filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx")])
        if file_path:
            processed_df = process_flipkart_data(file_path)
            show_output_window(processed_df, "flipkart_output.csv")
    elif platform == "Unicommerce":
        file_path = filedialog.askopenfilename(title="Upload Unicommerce File", filetypes=[("CSV files", "*.csv")])
        if file_path:
            processed_df = process_unicommerce_data(file_path)
            show_output_window(processed_df, "Unicommerce Data.csv")

# --- Tkinter GUI Window ---
root = tk.Tk()
root.title("Multi-Platform Data Processor")
root.geometry("400x250")
root.eval('tk::PlaceWindow . center')
# Apply dark theme to the main window
root.configure(bg='#2B2B2B')

style = ttk.Style(root)
# Change the default theme to 'clam' for better customization
style.theme_use('clam')
# Configure the style for a dark theme
style.configure(
    'TButton',
    font=('Helvetica', 12),
    background='#4E4E4E',
    foreground='white'
)
style.map(
    'TButton',
    background=[('active', '#6E6E6E')]
)
style.configure(
    'TLabel',
    font=('Helvetica', 14, 'bold'),
    background='#2B2B2B',
    foreground='white'
)

title_label = ttk.Label(root, text="Select Data Sheet to Process")
title_label.pack(pady=(20, 10))

# Buttons for each platform
amazon_button = ttk.Button(
    root,
    text="Process Amazon Data",
    command=lambda: handle_button_click("Amazon")
)
amazon_button.pack(pady=5)

flipkart_button = ttk.Button(
    root,
    text="Process Flipkart Data",
    command=lambda: handle_button_click("Flipkart")
)
flipkart_button.pack(pady=5)

unicommerce_button = ttk.Button(
    root,
    text="Process Unicommerce Data",
    command=lambda: handle_button_click("Unicommerce")
)
unicommerce_button.pack(pady=5)

# Run the main window
root.mainloop()
