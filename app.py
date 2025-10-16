import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection

root = tk.Tk()
root.title("Train Ticket Booking System")
root.geometry("700x500")

# --- Notebook (Tabs) ---
notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True)

# -----------------------
#  TAB 1: Add Passenger
# -----------------------
tab_passenger = tk.Frame(notebook)
notebook.add(tab_passenger, text="Passengers")

tk.Label(tab_passenger, text="NIC").grid(row=0, column=0, padx=10, pady=5)
entry_nic = tk.Entry(tab_passenger); entry_nic.grid(row=0, column=1)

tk.Label(tab_passenger, text="First Name").grid(row=1, column=0, padx=10, pady=5)
entry_fname = tk.Entry(tab_passenger); entry_fname.grid(row=1, column=1)

tk.Label(tab_passenger, text="Last Name").grid(row=2, column=0, padx=10, pady=5)
entry_lname = tk.Entry(tab_passenger); entry_lname.grid(row=2, column=1)

tk.Label(tab_passenger, text="Phone").grid(row=3, column=0, padx=10, pady=5)
entry_phone = tk.Entry(tab_passenger); entry_phone.grid(row=3, column=1)

tk.Label(tab_passenger, text="Address").grid(row=4, column=0, padx=10, pady=5)
entry_address = tk.Entry(tab_passenger); entry_address.grid(row=4, column=1)

def save_passenger():
    nic = entry_nic.get()
    fname = entry_fname.get()
    lname = entry_lname.get()
    phone = entry_phone.get()
    address = entry_address.get()

    if nic and fname:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO Passenger (NIC, F_name, L_name, Name, Phone_number, Address, User_ID) VALUES (%s,%s,%s,%s,%s,%s,%s)"
        cursor.execute(sql, (nic, fname, lname, f"{fname} {lname}", phone, address, 1))
        conn.commit()
        conn.close()
        messagebox.showinfo("Saved", f"Passenger {fname} saved!")
        entry_nic.delete(0, tk.END)
        entry_fname.delete(0, tk.END)
        entry_lname.delete(0, tk.END)
        entry_phone.delete(0, tk.END)
        entry_address.delete(0, tk.END)
    else:
        messagebox.showwarning("Error", "NIC and First Name required!")

tk.Button(tab_passenger, text="Save Passenger", command=save_passenger).grid(row=5, columnspan=2, pady=10)

# -----------------------
#  TAB 2: Book Ticket
# -----------------------
tab_booking = tk.Frame(notebook)
notebook.add(tab_booking, text="Booking")

tk.Label(tab_booking, text="Passenger").grid(row=0, column=0, padx=10, pady=5)
combo_passenger = ttk.Combobox(tab_booking); combo_passenger.grid(row=0, column=1)

tk.Label(tab_booking, text="Category").grid(row=1, column=0, padx=10, pady=5)
combo_category = ttk.Combobox(tab_booking); combo_category.grid(row=1, column=1)

tk.Label(tab_booking, text="Train").grid(row=2, column=0, padx=10, pady=5)
combo_train = ttk.Combobox(tab_booking); combo_train.grid(row=2, column=1)

def load_dropdowns():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT NIC, Name FROM Passenger")
    combo_passenger['values'] = [f"{nic} - {name}" for nic, name in cursor.fetchall()]

    cursor.execute("SELECT Ticket_Pricing_ID, Ticket_Category FROM Ticket_pricing")
    combo_category['values'] = [f"{id} - {cat}" for id, cat in cursor.fetchall()]

    cursor.execute("SELECT Train_Status_ID, Train_Number FROM Train_Status")
    combo_train['values'] = [f"{id} - Train {num}" for id, num in cursor.fetchall()]
    conn.close()

def book_ticket():
    nic = combo_passenger.get().split(" - ")[0]
    pricing_id = combo_category.get().split(" - ")[0]
    train_status_id = combo_train.get().split(" - ")[0]

    if nic and pricing_id and train_status_id:
        conn = get_connection()
        cursor = conn.cursor()
        sql = """INSERT INTO Ticket (Ticket_Pricing_ID, Ticket_StatusID, Train_Status_ID, NIC, Booked_date, Total_price) 
                 VALUES (%s, %s, %s, %s, CURDATE(), 500.00)"""
        cursor.execute(sql, (pricing_id, 1, train_status_id, nic))
        conn.commit()
        conn.close()
        messagebox.showinfo("Booked", "Ticket booked successfully!")
    else:
        messagebox.showwarning("Error", "All fields required!")

tk.Button(tab_booking, text="Book Ticket", command=book_ticket).grid(row=3, columnspan=2, pady=10)

# -----------------------
#  TAB 3: Reports
# -----------------------
tab_report = tk.Frame(notebook)
notebook.add(tab_report, text="Reports")

tree = ttk.Treeview(tab_report, columns=("id","passenger","train","category","price"), show="headings")
tree.heading("id", text="Ticket ID")
tree.heading("passenger", text="Passenger")
tree.heading("train", text="Train")
tree.heading("category", text="Category")
tree.heading("price", text="Price")
tree.pack(fill="both", expand=True)

def load_report():
    for row in tree.get_children():
        tree.delete(row)
    conn = get_connection()
    cursor = conn.cursor()
    sql = """
    SELECT t.Ticket_ID, p.Name, tr.Train_name, tp.Ticket_Category, t.Total_price
    FROM Ticket t
    JOIN Passenger p ON t.NIC = p.NIC
    JOIN Ticket_pricing tp ON t.Ticket_Pricing_ID = tp.Ticket_Pricing_ID
    JOIN Train_Status ts ON t.Train_Status_ID = ts.Train_Status_ID
    JOIN Train tr ON ts.Train_Number = tr.Train_Number;
    """
    cursor.execute(sql)
    for row in cursor.fetchall():
        tree.insert("", tk.END, values=row)
    conn.close()

tk.Button(tab_report, text="Refresh Report", command=load_report).pack(pady=10)

# Load dropdowns when booking tab is selected
def on_tab_change(event):
    selected = event.widget.tab(event.widget.index("current"))["text"]
    if selected == "Booking":
        load_dropdowns()
    elif selected == "Reports":
        load_report()

notebook.bind("<<NotebookTabChanged>>", on_tab_change)

root.mainloop()
