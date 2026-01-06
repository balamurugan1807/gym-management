import tkinter as tk
from tkinter import messagebox, ttk, filedialog
from PIL import Image, ImageTk
import sqlite3
import os
from datetime import datetime, timedelta
import pywhatkit as kit

conn = sqlite3.connect("gym.db")
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,email TEXT NOT NULL,phone TEXT UNIQUE NOT NULL,password TEXT NOT NULL)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS members (id INTEGER PRIMARY KEY,name TEXT NOT NULL,phone TEXT NOT NULL,address TEXT,age INTEGER,job TEXT,photo_path TEXT)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS trainers (id INTEGER PRIMARY KEY,name TEXT NOT NULL,phone TEXT NOT NULL,specialization TEXT,experience TEXT,salary REAL,photo_path TEXT)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS inventory (id INTEGER PRIMARY KEY,item TEXT NOT NULL,qty INTEGER,price REAL,purchase_date TEXT,photo_path TEXT)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS memberships (member_id INTEGER,plan TEXT,start_date TEXT,end_date TEXT,payment_mode TEXT,FOREIGN KEY(member_id) REFERENCES members(id))""")
conn.commit()

def switch_frame(frame):
    frame.tkraise()

def upload_photo(entry_widget):
    filename = filedialog.askopenfilename(title="Select Image",filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp")])
    if filename:
        entry_widget.delete(0, tk.END)
        entry_widget.insert(0, filename)

def next_sequential_id(table_name):
    cursor.execute(f"SELECT MAX(id) FROM {table_name}")
    last_id = cursor.fetchone()[0]
    return 1 if last_id is None else last_id + 1

def ensure_e164(phone: str, default_cc="+91"):
    p = phone.strip().replace(" ", "")
    if p.startswith("+"):
        return p
    if p.startswith("0"):
        p = p.lstrip("0")
    return default_cc + p

# Tkinter Setup
root = tk.Tk()
root.title("Gym Management System")
root.geometry("1920x1080")

container = tk.Frame(root)
container.pack(fill="both", expand=True)
container.grid_rowconfigure(0, weight=1)
container.grid_columnconfigure(0, weight=1)

def safe_bg(path, size=(1920,1080)):
    try:
        img = Image.open(path).resize(size)
        return ImageTk.PhotoImage(img)
    except Exception:
        return None

bg_photo1 = safe_bg(r"C:\Users\S BALAMURUGAN\OneDrive\Pictures\gym009.jpg")
bg_photo2 = safe_bg(r"C:\Users\S BALAMURUGAN\OneDrive\Pictures\gym2.jpg")
bg_photo3 = safe_bg(r"C:\Users\S BALAMURUGAN\OneDrive\Pictures\gym1.jpg")

# Register Page
register_page = tk.Frame(container)
register_page.grid(row=0, column=0, sticky="nsew")
canvas_r = tk.Canvas(register_page, highlightthickness=0)
canvas_r.pack(fill="both", expand=True)
if bg_photo1:
    canvas_r.create_image(0,0,image=bg_photo1, anchor="nw")
canvas_r.create_text(970,80,text="Register Page:",font=("Arial",36,"bold"),fill="#d8f3dc")

canvas_r.create_text(700,160,text="Name:",font=("Arial",16,"bold"),fill="white")
name_entry = tk.Entry(register_page,font=("Arial",16),width=30)
canvas_r.create_window(1000,160,window=name_entry)

canvas_r.create_text(700,220,text="Email:",font=("Arial",16,"bold"),fill="white")
email_entry = tk.Entry(register_page,font=("Arial",16),width=30)
canvas_r.create_window(1000,220,window=email_entry)

canvas_r.create_text(700,280,text="Phone:",font=("Arial",16,"bold"),fill="white")
phone_entry = tk.Entry(register_page,font=("Arial",16),width=30)
canvas_r.create_window(1000,280,window=phone_entry)

canvas_r.create_text(700,340,text="Password:",font=("Arial",16,"bold"),fill="white")
password_entry = tk.Entry(register_page,font=("Arial",16),width=30,show="*")
canvas_r.create_window(1000,340,window=password_entry)

def register_user():
    name = name_entry.get().strip()
    email = email_entry.get().strip()
    phone = phone_entry.get().strip()
    password = password_entry.get().strip()
    if not (name and email and phone and password):
        messagebox.showerror("Error","All fields are required!")
        return
    try:
        cursor.execute("INSERT INTO users (name,email,phone,password) VALUES (?,?,?,?)",
                       (name,email,phone,password))
        conn.commit()
        messagebox.showinfo("Success","Registration successful!")
        switch_frame(login_page)
    except sqlite3.IntegrityError:
        messagebox.showerror("Error","Phone number already registered!")

btn_register = tk.Button(register_page,text="Submit",font=("Arial",13,"bold"),
                         bg="#d6ccc2",fg="black",command=register_user)
canvas_r.create_window(1300,340,window=btn_register)

login_link = tk.Button(register_page,text="Already have an account? Login",
                       font=("Arial",12),bg="#d6ccc2",fg="black",
                       command=lambda:switch_frame(login_page))
canvas_r.create_window(1300,390,window=login_link)

#  Login Page
login_page = tk.Frame(container)
login_page.grid(row=0,column=0,sticky="nsew")
canvas_l = tk.Canvas(login_page, highlightthickness=0)
canvas_l.pack(fill="both", expand=True)
if bg_photo2:
    canvas_l.create_image(0,0,image=bg_photo2, anchor="nw")
canvas_l.create_text(940,180,text="Login Page:",font=("Arial",36,"bold"),fill="white")

canvas_l.create_text(780,280,text="Phone:",font=("Arial",16,"bold"),fill="white")
login_phone = tk.Entry(login_page,font=("Arial",16),width=30)
canvas_l.create_window(1080,280,window=login_phone)

canvas_l.create_text(780,340,text="Password:",font=("Arial",16,"bold"),fill="white")
login_password = tk.Entry(login_page,font=("Arial",16),width=30,show="*")
canvas_l.create_window(1080,340,window=login_password)

def login_user():
    phone = login_phone.get().strip()
    password = login_password.get().strip()
    cursor.execute("SELECT * FROM users WHERE phone=? AND password=?",(phone,password))
    user = cursor.fetchone()
    if user:
        messagebox.showinfo("Success",f"Welcome {user[1]}!")
        switch_frame(mainmenu)
    else:
        messagebox.showerror("Error","Invalid phone or password")

btn_login = tk.Button(login_page,text="Login",font=("Arial",13,"bold"),
                      bg="#d6ccc2",fg="black",command=login_user)
canvas_l.create_window(1380,340,window=btn_login)

register_link = tk.Button(login_page,text="Don't have an account? Register",
                          font=("Arial",12),bg="#d6ccc2",fg="black",
                          command=lambda:switch_frame(register_page))
canvas_l.create_window(1460,390,window=register_link)

#  Main Menu
mainmenu = tk.Frame(container,bg="black")
mainmenu.grid(row=0,column=0,sticky="nsew")
canvas_m = tk.Canvas(mainmenu, highlightthickness=0)
canvas_m.pack(fill="both", expand=True)
if bg_photo3:
    canvas_m.create_image(0,0,image=bg_photo3, anchor="nw")
canvas_m.create_text(950,80,text="WELCOME TO FITZONE GYM",font=("Arial",45,"bold"),fill="#dde5b6")

btn_frame = tk.Frame(mainmenu,bg="black")
canvas_m.create_window(640,420,window=btn_frame)

buttons = [
    ("Add Member", lambda:switch_frame(add_member)),
    ("Renew Membership", lambda:switch_frame(renew_membership)),
    ("Show Members", lambda:switch_frame(show_member)),
    ("Add Trainer", lambda:switch_frame(add_trainer)),
    ("Show Trainers", lambda:switch_frame(show_trainer)),
    ("Add Inventory", lambda:switch_frame(add_inventory)),
    ("Show Inventory", lambda:switch_frame(show_inventory)),
    ("Membership Plans", lambda:switch_frame(membership_plans)),
    ("Logout", lambda:switch_frame(login_page))
]

x1,x2 = 700,1200
y_start = 200
y_gap = 150
for i,(text,cmd) in enumerate(buttons):
    x = x1 if i%2==0 else x2
    y = y_start + (i//2)*y_gap
    canvas_m.create_window(x,y,window=tk.Button(canvas_m,text=text,font=("Arial",16,"bold"),
                                                 width=20,height=2,bg="#8d595d",fg="black",command=cmd))

# Add Member
add_member = tk.Frame(container,bg="black")
add_member.grid(row=0,column=0,sticky="nsew")
tk.Label(add_member,text=" Add Member",font=("Arial",22,"bold"),bg="black",fg="yellow").pack(pady=20)
member_entries={}
for f in ["Name","Phone","Address","Age","Profession"]:
    tk.Label(add_member,text=f,font=("Arial",14),bg="black",fg="white").pack()
    e=tk.Entry(add_member,font=("Arial",14),bg="black",fg="white",insertbackground="white")
    e.pack(pady=5)
    member_entries[f]=e
tk.Label(add_member,text="Photo",font=("Arial",14),bg="black",fg="white").pack()
member_photo=tk.Entry(add_member,font=("Arial",14),width=40,bg="black",fg="white",insertbackground="white")
member_photo.pack(pady=5)
tk.Button(add_member,text="Upload Photo",command=lambda:upload_photo(member_photo)).pack(pady=5)

def save_member():
    mid = next_sequential_id("members")
    cursor.execute("INSERT INTO members VALUES (?,?,?,?,?,?,?)",(
        mid,
        member_entries["Name"].get().strip(),
        member_entries["Phone"].get().strip(),
        member_entries["Address"].get().strip(),
        member_entries["Age"].get().strip(),
        member_entries["Profession"].get().strip(),
        member_photo.get().strip()
    ))
    conn.commit()
    messagebox.showinfo("Success",f"Member saved with ID: {mid:04d}")

tk.Button(add_member,text="Save",font=("Arial",16),bg="green",fg="white",command=save_member).pack(pady=20)
tk.Button(add_member,text="Back",font=("Arial",14),bg="red",fg="white",command=lambda:switch_frame(mainmenu)).pack()

#  Show Members
show_member = tk.Frame(container,bg="black")
show_member.grid(row=0,column=0,sticky="nsew")
tk.Label(show_member,text="Search Member by ID",font=("Arial",22,"bold"),bg="black",fg="yellow").pack(pady=20)
search_entry = tk.Entry(show_member,font=("Arial",16))
search_entry.pack(pady=10)

def search_member():
    mid = search_entry.get().strip()
    if not mid.isdigit():
        messagebox.showerror("Error","Enter valid numeric ID")
        return
    mid=int(mid)
    cursor.execute("SELECT * FROM members WHERE id=?",(mid,))
    m = cursor.fetchone()
    if not m:
        messagebox.showerror("Error","Member not found")
        return

    detail_win = tk.Toplevel(root)
    detail_win.title(f"Member {m[1]}")
    detail_win.geometry("1000x950")
    detail_win.configure(bg="black")
    labels=["ID","Name","Phone","Address","Age","Profession"]
    for i,lbl in enumerate(labels):
        tk.Label(detail_win,text=f"{lbl}: {m[i]}",font=("Arial",14),
                 bg="black",fg="white",anchor="w").pack(pady=4,fill="x")
    if m[6] and os.path.exists(m[6]):
        try:
            img = Image.open(m[6]).resize((200,200))
            photo_img=ImageTk.PhotoImage(img)
            img_label=tk.Label(detail_win,image=photo_img,bg="black")
            img_label.image=photo_img
            img_label.pack(pady=10)
        except Exception as e:
            tk.Label(detail_win,text=f"[Photo Error: {e}]",fg="red",bg="black").pack()
    else:
        tk.Label(detail_win,text="No photo available",fg="yellow",bg="black").pack()
    cursor.execute("SELECT plan,start_date,end_date FROM memberships WHERE member_id=? ORDER BY end_date DESC LIMIT 1",(mid,))
    plan=cursor.fetchone()
    if plan:
        plan_name,start_date,end_date=plan
        start_dt = datetime.strptime(start_date,"%Y-%m-%d")
        end_dt = datetime.strptime(end_date,"%Y-%m-%d")
        days_left = max((end_dt-datetime.now()).days,0)
        tk.Label(detail_win,text=f"Plan: {plan_name}",bg="black",fg="cyan",font=("Arial",13)).pack(pady=3)
        tk.Label(detail_win,text=f"Start Date: {start_date}",bg="black",fg="cyan",font=("Arial",13)).pack(pady=3)
        tk.Label(detail_win,text=f"End Date: {end_date}",bg="black",fg="cyan",font=("Arial",13)).pack(pady=3)
        tk.Label(detail_win,text=f"Days Left: {days_left} day(s)",bg="black",fg="cyan",font=("Arial",13)).pack(pady=3)
    else:
        tk.Label(detail_win,text="No Plan Assigned",bg="black",fg="red",font=("Arial",13)).pack(pady=5)

tk.Button(show_member,text="Search",font=("Arial",14),bg="green",fg="white",command=search_member).pack(pady=10)
tk.Button(show_member,text="Back",font=("Arial",14),bg="red",fg="white",command=lambda:switch_frame(mainmenu)).pack(pady=5)

# Renew Membership
renew_membership = tk.Frame(container,bg="black")
renew_membership.grid(row=0,column=0,sticky="nsew")
tk.Label(renew_membership,text="Renew Membership",font=("Arial",22,"bold"),bg="black",fg="yellow").pack(pady=20)
tk.Label(renew_membership,text="Enter Member ID:",font=("Arial",14),bg="black",fg="white").pack()
renew_id = tk.Entry(renew_membership,font=("Arial",14),bg="black",fg="white",insertbackground="white")
renew_id.pack(pady=6)
member_info = tk.Label(renew_membership,text="",font=("Arial",14),bg="black",fg="white")
member_info.pack(pady=8)

PLAN_META={
    "Basic Monthly": (30,1000),
    "Standard Monthly": (30,1500),
    "Premium Monthly": (30,2000),
    "Quarterly Basic": (90,2500),
    "Quarterly Premium": (90,4000),
    "Half-Yearly": (180,5000),
    "Half-Yearly Premium": (180,6500),
    "Yearly Basic": (365,8000),
    "Yearly Premium": (365,12000),
    "Lifetime": (36500,20000)
}
plan_var = tk.StringVar(value="Basic Monthly")
payment_var = tk.StringVar(value="Cash")

def fetch_member():
    mid = renew_id.get().strip()
    if not mid.isdigit():
        member_info.config(text="Invalid Member ID")
        return
    cursor.execute("SELECT name,phone FROM members WHERE id=?",(mid,))
    m=cursor.fetchone()
    if m:
        member_info.config(text=f"Name: {m[0]} | Phone: {m[1]}")
    else:
        member_info.config(text="Member not found")

tk.Button(renew_membership,text="Fetch Member",font=("Arial",12),bg="blue",fg="white",
          command=fetch_member).pack(pady=6)
tk.Label(renew_membership,text="Select Plan:",font=("Arial",14),bg="black",fg="white").pack()
plan_combo = ttk.Combobox(renew_membership,textvariable=plan_var,values=list(PLAN_META.keys()),
                          font=("Arial",12),state="readonly",width=28)
plan_combo.pack(pady=5)
tk.Label(renew_membership,text="Payment Mode:",font=("Arial",14),bg="black",fg="white").pack()
pay_combo = ttk.Combobox(renew_membership,textvariable=payment_var,values=["Cash","Online"],
                         font=("Arial",12),state="readonly",width=28)
pay_combo.pack(pady=5)

def renew_now():
    mid_text = renew_id.get().strip()
    if not mid_text.isdigit():
        messagebox.showerror("Error","Enter valid numeric Member ID")
        return
    mid=int(mid_text)
    cursor.execute("SELECT name,phone FROM members WHERE id=?",(mid,))
    member=cursor.fetchone()
    if not member:
        messagebox.showerror("Error","Member not found")
        return

    plan_selected = plan_var.get()
    days, price = PLAN_META[plan_selected]

    start_date = datetime.now()
    end_date = start_date + timedelta(days=days)


    cursor.execute("INSERT INTO memberships VALUES (?,?,?,?,?)",(mid, plan_selected, start_date.strftime("%Y-%m-%d"),
                    end_date.strftime("%Y-%m-%d"), payment_var.get()))
    conn.commit()

    days_left = (end_date - start_date).days
    pay_mode = payment_var.get()


    messagebox.showinfo("Success", f"Membership renewed: {plan_selected} till {end_date.strftime('%d-%m-%Y')} ({pay_mode})")


    if pay_mode == "Online":
        bill_msg = f"""Hello {member[0]},

Your membership has been renewed successfully 

Plan: {plan_selected}  
Amount: ₹{price}  
Start Date: {start_date.strftime('%d/%m/%Y')}  
End Date: {end_date.strftime('%d/%m/%Y')}  
Days Left: {days_left}  

Thank you for choosing our gym """

        try:
            phone_full = ensure_e164(member[1])
            kit.sendwhatmsg_instantly(phone_full, bill_msg, wait_time=15, tab_close=True)
            messagebox.showinfo("WhatsApp", f"Bill sent to {member[0]} ")
        except Exception as e:
            messagebox.showerror("WhatsApp Error", f"Could not send bill:\n{e}")

tk.Button(renew_membership,text="Renew Membership",font=("Arial",14),bg="green",fg="white",
          command=renew_now).pack(pady=15)
tk.Button(renew_membership,text="Back",font=("Arial",14),bg="red",fg="white",
          command=lambda:switch_frame(mainmenu)).pack(pady=5)

# Add Trainers

add_trainer = tk.Frame(container, bg="black")
add_trainer.grid(row=0, column=0, sticky="nsew")

tk.Label(add_trainer, text=" Add Trainer", font=("Arial", 22, "bold"), bg="black", fg="yellow").pack(pady=20)
trainer_entries = {}
for f in ["Name", "Phone", "Specialization", "Experience", "Salary"]:
    tk.Label(add_trainer, text=f, font=("Arial", 14), bg="black", fg="white").pack()
    e = tk.Entry(add_trainer, font=("Arial", 14), bg="black", fg="white", insertbackground="white")
    e.pack(pady=5)
    trainer_entries[f] = e

tk.Label(add_trainer, text="Photo", font=("Arial", 14), bg="black", fg="white").pack()
trainer_photo = tk.Entry(add_trainer, font=("Arial", 14), width=40, bg="black", fg="white", insertbackground="white")
trainer_photo.pack(pady=5)
tk.Button(add_trainer, text="Upload Photo", command=lambda: upload_photo(trainer_photo)).pack(pady=5)

def save_trainer():
    tid = next_sequential_id("trainers")
    cursor.execute("INSERT INTO trainers VALUES (?, ?, ?, ?, ?, ?, ?)", (
        tid,
        trainer_entries["Name"].get().strip(),
        trainer_entries["Phone"].get().strip(),
        trainer_entries["Specialization"].get().strip(),
        trainer_entries["Experience"].get().strip(),
        trainer_entries["Salary"].get().strip(),
        trainer_photo.get().strip()
    ))
    conn.commit()
    messagebox.showinfo("Success", f"Trainer saved with ID: {tid:04d}")

tk.Button(add_trainer, text="Save", font=("Arial", 16), bg="green", fg="white", command=save_trainer).pack(pady=20)
tk.Button(add_trainer, text="Back", font=("Arial", 14), bg="red", fg="white", command=lambda: switch_frame(mainmenu)).pack()
show_trainer = tk.Frame(container, bg="black")
show_trainer.grid(row=0, column=0, sticky="nsew")
#show trainers

tk.Label(show_trainer, text="Search Trainer by ID", font=("Arial", 22, "bold"), bg="black", fg="yellow").pack(pady=20)
trainer_search = tk.Entry(show_trainer, font=("Arial", 16))
trainer_search.pack(pady=10)

def search_trainer():
    tid = trainer_search.get().strip()
    if not tid.isdigit():
        messagebox.showerror("Error","Enter valid numeric ID")
        return
    tid = int(tid)
    cursor.execute("SELECT * FROM trainers WHERE id=?", (tid,))
    t = cursor.fetchone()
    if not t:
        messagebox.showerror("Error","Trainer not found")
        return

    detail_win = tk.Toplevel(root)
    detail_win.title(f"Trainer {t[1]}")
    detail_win.geometry("500x600")
    detail_win.configure(bg="black")
    labels = ["ID", "Name", "Phone", "Specialization", "Experience", "Salary"]
    for i, lbl in enumerate(labels):
        tk.Label(detail_win, text=f"{lbl}: {t[i]}", font=("Arial",14),
                 bg="black", fg="white", anchor="w").pack(pady=4, fill="x")
    if t[6] and os.path.exists(t[6]):
        try:
            img = Image.open(t[6]).resize((200,200))
            photo_img = ImageTk.PhotoImage(img)
            img_label = tk.Label(detail_win, image=photo_img, bg="black")
            img_label.image = photo_img
            img_label.pack(pady=10)
        except Exception as e:
            tk.Label(detail_win, text=f"[Photo Error: {e}]", fg="red", bg="black").pack()
    else:
        tk.Label(detail_win, text="No photo available", fg="yellow", bg="black").pack()

tk.Button(show_trainer, text="Search", font=("Arial", 14), bg="green", fg="white", command=search_trainer).pack(pady=10)
tk.Button(show_trainer, text="Back", font=("Arial", 14), bg="red", fg="white", command=lambda: switch_frame(mainmenu)).pack(pady=5)

# Add Inventory
add_inventory = tk.Frame(container, bg="black")
add_inventory.grid(row=0, column=0, sticky="nsew")

tk.Label(add_inventory, text="➕ Add Inventory", font=("Arial", 22, "bold"), bg="black", fg="yellow").pack(pady=20)
inventory_entries = {}
for f in ["Item", "Qty", "Price", "Purchase Date"]:
    tk.Label(add_inventory, text=f, font=("Arial", 14), bg="black", fg="white").pack()
    e = tk.Entry(add_inventory, font=("Arial", 14), bg="black", fg="white", insertbackground="white")
    e.pack(pady=5)
    inventory_entries[f] = e

tk.Label(add_inventory, text="Photo", font=("Arial", 14), bg="black", fg="white").pack()
inv_photo = tk.Entry(add_inventory, font=("Arial", 14), width=40, bg="black", fg="white", insertbackground="white")
inv_photo.pack(pady=5)
tk.Button(add_inventory, text="Upload Photo", command=lambda: upload_photo(inv_photo)).pack(pady=5)

def save_inventory():
    iid = next_sequential_id("inventory")
    cursor.execute("INSERT INTO inventory VALUES (?, ?, ?, ?, ?, ?)", (
        iid,
        inventory_entries["Item"].get().strip(),
        inventory_entries["Qty"].get().strip
        (),
        inventory_entries["Price"].get().strip(),
        inventory_entries["Purchase Date"].get().strip(),
        inv_photo.get().strip()
    ))
    conn.commit()
    messagebox.showinfo("Success", f"Inventory saved with ID: {iid:04d}")

tk.Button(add_inventory, text="Save", font=("Arial", 16), bg="green", fg="white", command=save_inventory).pack(pady=20)
tk.Button(add_inventory, text="Back", font=("Arial", 14), bg="red", fg="white", command=lambda: switch_frame(mainmenu)).pack()

# Show Inventory
show_inventory = tk.Frame(container, bg="black")
show_inventory.grid(row=0, column=0, sticky="nsew")

tk.Label(show_inventory, text="📦 Inventory List", font=("Arial", 22, "bold"), bg="black", fg="yellow").pack(pady=20)

inv_table = ttk.Treeview(show_inventory, columns=("ID", "Item", "Qty", "Price"), show="headings", height=18)
for col in ("ID", "Item", "Qty", "Price"):
    inv_table.heading(col, text=col)
    inv_table.column(col, width=160 if col=="Item" else 120, anchor="center")
inv_table.pack(pady=10)

def load_inventory():
    inv_table.delete(*inv_table.get_children())
    cursor.execute("SELECT id, item, qty, price FROM inventory")
    for row in cursor.fetchall():
        display = (f"{row[0]:04d}", row[1], row[2], row[3])
        inv_table.insert("", tk.END, values=display)

load_inventory()

def on_inv_double_click(event):
    selected = inv_table.selection()
    if not selected:
        return
    item = inv_table.item(selected[0])
    iid = int(item['values'][0])
    cursor.execute("SELECT * FROM inventory WHERE id=?", (iid,))
    inv = cursor.fetchone()
    if not inv:
        messagebox.showerror("Error", "Inventory not found")
        return

    detail_win = tk.Toplevel(root)
    detail_win.title(f"Inventory {inv[1]}")
    detail_win.geometry("500x550")
    detail_win.configure(bg="black")
    labels = ["ID", "Item", "Qty", "Price", "Purchase Date"]
    for i, lbl in enumerate(labels):
        tk.Label(detail_win, text=f"{lbl}: {inv[i]}", font=("Arial",14),
                 bg="black", fg="white", anchor="w").pack(pady=4, fill="x")
    if inv[5] and os.path.exists(inv[5]):
        try:
            img = Image.open(inv[5]).resize((200,200))
            photo_img = ImageTk.PhotoImage(img)
            img_label = tk.Label(detail_win, image=photo_img, bg="black")
            img_label.image = photo_img
            img_label.pack(pady=10)
        except Exception as e:
            tk.Label(detail_win, text=f"[Photo Error: {e}]", fg="red", bg="black").pack()
    else:
        tk.Label(detail_win, text="No photo available", fg="yellow", bg="black").pack()

inv_table.bind("<Double-1>", on_inv_double_click)

tk.Button(show_inventory, text="Refresh", command=load_inventory, bg="blue", fg="white").pack(pady=10)
tk.Button(show_inventory, text="Back", font=("Arial", 14), bg="red", fg="white", command=lambda: switch_frame(mainmenu)).pack()

# Membership Plans
membership_plans = tk.Frame(container, bg="black")
membership_plans.grid(row=0, column=0, sticky="nsew")

tk.Label(membership_plans, text="Membership Plans", font=("Arial", 24, "bold"), bg="black", fg="yellow").pack(pady=20)
plans_display = [
    ("Basic Monthly", "30 Days - ₹1000"),
    ("Standard Monthly", "30 Days - ₹1500"),
    ("Premium Monthly", "30 Days - ₹2000"),
    ("Quarterly Basic", "90 Days - ₹2500"),
    ("Quarterly Premium", "90 Days - ₹4000"),
    ("Half-Yearly", "180 Days - ₹5000"),
    ("Half-Yearly Premium", "180 Days - ₹6500"),
    ("Yearly Basic", "365 Days - ₹8000"),
    ("Yearly Premium", "365 Days - ₹12000"),
    ("Lifetime", "One-time - ₹20000")
]
for plan, detail in plans_display:
    tk.Label(membership_plans, text=f"{plan}: {detail}", font=("Arial", 16), bg="black", fg="white").pack(pady=4)

tk.Button(membership_plans, text="Back", font=("Arial", 14), bg="red", fg="white",
          command=lambda: switch_frame(mainmenu)).pack(pady=20)

switch_frame(login_page)
root.mainloop()
