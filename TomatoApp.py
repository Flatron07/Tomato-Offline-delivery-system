import tkinter as tk
from tkinter import messagebox
import mysql.connector
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ====== THEME SETTINGS ======
THEMES = {
    "light": {"bg": "white", "fg": "#111111", "button_bg": "#ffdddd", "button_fg": "#111111"},
    "dark": {"bg": "#1a1a1a", "fg": "white", "button_bg": "#333333", "button_fg": "white"}
}
current_theme = "light"

def apply_theme(widget, theme):
    colors = THEMES[theme]
    for opt in ("bg", "background"):
        try:
            widget.configure(**{opt: colors["bg"]})
            break
        except:
            pass
    for opt in ("fg", "foreground"):
        try:
            widget.configure(**{opt: colors["fg"]})
            break
        except:
            pass
    if isinstance(widget, tk.Listbox):
        widget.configure(selectbackground="#ff6b6b", selectforeground="white")
    if isinstance(widget, tk.Text):
        widget.configure(insertbackground=colors["fg"])
    for child in widget.winfo_children():
        apply_theme(child, theme)

# ====== MySQL Connection ======
def db_conn():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="tomato_app",
        connection_timeout=3
    )

def register_user(u, p):
    try:
        conn = db_conn()
        cur = conn.cursor()
        cur.execute("INSERT INTO users(username, password) VALUES(%s, %s)", (u, p))
        conn.commit()
        return True, "Registered successfully."
    except mysql.connector.IntegrityError:
        return False, "Username already exists."
    except Exception as e:
        return False, f"DB error: {e}"
    finally:
        try:
            cur.close(); conn.close()
        except:
            pass

def check_login(u, p):
    try:
        conn = db_conn()
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM users WHERE username=%s AND password=%s", (u, p))
        return bool(cur.fetchone())
    except Exception as e:
        messagebox.showerror("Database", f"DB error: {e}")
        return False
    finally:
        try:
            cur.close(); conn.close()
        except:
            pass

def label(parent, text, size=13, bold=False):
    f = ("Arial", size, "bold" if bold else "normal")
    colors = THEMES[current_theme]
    l = tk.Label(parent, text=text, font=f, bg=colors["bg"], fg=colors["fg"])
    l.pack()
    return l

def button(parent, text, cmd, width=None):
    colors = THEMES[current_theme]
    return tk.Button(
        parent, text=text, command=cmd,
        width=width or 12,
        bg=colors["button_bg"],
        fg=colors["button_fg"],
        relief="solid"
    )

def themed_listbox(parent):
    colors = THEMES[current_theme]
    return tk.Listbox(
        parent, bg=colors["bg"], fg=colors["fg"],
        highlightthickness=0, selectbackground="#ff6b6b", selectforeground="white"
    )

# ====== Coupons ======
COUPONS = {
    "FOOD10": {"percent": 0.10, "flat": 0.0, "cap": None},
    "TRY20": {"percent": 0.20, "flat": 0.0, "cap": None},
    "SAVE50": {"percent": 0.0, "flat": 50.0, "cap": None},
    "DINNER30": {"percent": 0.30, "flat": 0.0, "cap": 100.0},
    "TOMATO5": {"percent": 0.05, "flat": 0.0, "cap": None}
}

def calculate_discounted_total(subtotal, code):
    if not code:
        return subtotal, 0.0
    code = code.strip().upper()
    c = COUPONS.get(code)
    if not c:
        return subtotal, 0.0
    percent_amt = subtotal * c["percent"]
    if c["cap"] is not None:
        percent_amt = min(percent_amt, c["cap"])
    discount = min(percent_amt + c["flat"], subtotal)
    return subtotal - discount, discount

# ====== Random ratings for pie chart ======
random_ratings_cache = {}
def random_rating_counts():
    counts = np.random.randint(0, 10, size=5)
    if counts.sum() == 0:
        counts[np.random.randint(0, 5)] = 1
    return {i+1: int(counts[i]) for i in range(5)}

# ====== Login Window ======
class LoginWindow:
    def __init__(self, master):
        self.master = master
        master.title("Tomato - Login")
        master.geometry("400x280")
        master.configure(bg=THEMES[current_theme]["bg"])

        label(master, "🍅 Tomato App", 20, True)
        label(master, "Login or Register", 13)

        tk.Label(master, text="Username:", bg=THEMES[current_theme]["bg"], fg=THEMES[current_theme]["fg"]).pack()
        self.username_entry = tk.Entry(master)
        self.username_entry.pack()

        tk.Label(master, text="Password:", bg=THEMES[current_theme]["bg"], fg=THEMES[current_theme]["fg"]).pack()
        self.password_entry = tk.Entry(master, show="*")
        self.password_entry.pack()

        tk.Frame(master, height=10, bg=THEMES[current_theme]["bg"]).pack()

        button(master, "Login", self.login).pack(pady=3)
        button(master, "Register", self.register).pack(pady=3)

    def get_creds(self):
        u = self.username_entry.get().strip()
        p = self.password_entry.get().strip()
        return u, p

    def register(self):
        u, p = self.get_creds()
        if u == "" or p == "":
            messagebox.showwarning("Input", "Enter username and password.")
            return
        ok, msg = register_user(u, p)
        if ok:
            messagebox.showinfo("Success", msg)
        else:
            messagebox.showerror("Error", msg)

    def login(self):
        u, p = self.get_creds()
        if u == "" or p == "":
            messagebox.showwarning("Input", "Enter username and password.")
            return
        if check_login(u, p):
            messagebox.showinfo("Welcome", f"Logged in as {u}")
            self.master.destroy()
            open_main_app(u)
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

# ====== Main App ======
class MainApp:
    def __init__(self, master, username):
        self.master = master
        self.username = username
        self.cart = []
        self.current_rest_idx = None

        master.title("Tomato - Main")
        master.geometry("900x550")
        master.configure(bg=THEMES[current_theme]["bg"])

        top = tk.Frame(master, bg=THEMES[current_theme]["bg"])
        top.pack(fill="x")

        label(top, "🍅 Tomato", 20, True)
        tk.Label(top, text="Logged in: " + username,
                 bg=THEMES[current_theme]["bg"], fg=THEMES[current_theme]["fg"]).pack(side="right", padx=10)

        tk.Button(top, text="Switch Theme", command=self.toggle_theme,
                  bg=THEMES[current_theme]["button_bg"],
                  fg=THEMES[current_theme]["button_fg"]).pack(side="right", padx=10)

        content = tk.Frame(master, bg=THEMES[current_theme]["bg"])
        content.pack(fill="both", expand=True)

        self.left = tk.Frame(content, bg="#f9f9f9", bd=1, relief="solid")
        self.left.pack(side="left", fill="y", padx=(10, 5), pady=10)

        self.right = tk.Frame(content, bg=THEMES[current_theme]["bg"], bd=1, relief="solid")
        self.right.pack(side="right", fill="both", expand=True, padx=(5, 10), pady=10)

        label(self.left, "Restaurants", 15, True)

        self.restaurant_list = themed_listbox(self.left)
        self.restaurant_list.pack(fill="both", expand=True, padx=5, pady=5)

        for r in restaurants:
            self.restaurant_list.insert(tk.END, r["name"] + " (" + r["cuisine"] + ")")

        self.restaurant_list.bind("<<ListboxSelect>>", self.show_menu)
        self.show_welcome()

    def toggle_theme(self):
        global current_theme
        current_theme = "dark" if current_theme == "light" else "light"
        apply_theme(self.master, current_theme)

    def show_welcome(self):
        for w in self.right.winfo_children():
            w.destroy()
        label(self.right, "Welcome to Tomato", 16, True)
        tk.Label(self.right, text="Select a restaurant to view menu.",
                 bg=THEMES[current_theme]["bg"], fg=THEMES[current_theme]["fg"]).pack()

    def show_menu(self, event=None):
        for w in self.right.winfo_children():
            w.destroy()
        sel = self.restaurant_list.curselection()
        if not sel:
            self.show_welcome()
            return
        self.current_rest_idx = sel[0]
        r = restaurants[self.current_rest_idx]
        label(self.right, "Menu - " + r["name"], 15, True)

        for item in r["menu"]:
            frame = tk.Frame(self.right, bg=THEMES[current_theme]["bg"])
            frame.pack(fill="x", pady=3)
            tk.Label(frame, text=f"{item['name']} - ₹{item['price']}",
                     bg=THEMES[current_theme]["bg"], fg=THEMES[current_theme]["fg"]).pack(side="left")
            tk.Button(frame, text="Add", command=lambda i=item: self.add_to_cart(i),
                      bg=THEMES[current_theme]["button_bg"],
                      fg=THEMES[current_theme]["button_fg"]).pack(side="right")

        btn_row = tk.Frame(self.right, bg=THEMES[current_theme]["bg"])
        btn_row.pack(pady=10, fill="x")
        button(btn_row, "View Cart", self.show_cart).pack(side="left", padx=(0, 6))
        tk.Button(btn_row, text="Ratings", command=self.open_ratings_popup,
                  bg=THEMES[current_theme]["button_bg"],
                  fg=THEMES[current_theme]["button_fg"], width=12).pack(side="left")

    def add_to_cart(self, item):
        for c in self.cart:
            if c["name"] == item["name"]:
                c["qty"] += 1
                messagebox.showinfo("Added", item["name"] + " added to cart.")
                return
        self.cart.append({"name": item["name"], "price": item["price"], "qty": 1})
        messagebox.showinfo("Added", item["name"] + " added to cart.")

    def show_cart(self):
        for w in self.right.winfo_children():
            w.destroy()
        label(self.right, "🛒 Your Cart", 15, True)

        if len(self.cart) == 0:
            tk.Label(self.right, text="Cart is empty.", bg=THEMES[current_theme]["bg"],
                     fg=THEMES[current_theme]["fg"]).pack()
            button(self.right, "Back to Menu", self.show_welcome).pack()
            return

        subtotal = 0
        for it in self.cart:
            subtotal += it["price"] * it["qty"]
            row = tk.Frame(self.right, bg=THEMES[current_theme]["bg"])
            row.pack(fill="x", pady=2)
            tk.Label(row, text=f"{it['name']} - ₹{it['price']} x {it['qty']}",
                     bg=THEMES[current_theme]["bg"], fg=THEMES[current_theme]["fg"]).pack(side="left")
            tk.Button(row, text="+", command=lambda x=it: self.change_qty(x, 1), width=3,
                      bg=THEMES[current_theme]["button_bg"],
                      fg=THEMES[current_theme]["button_fg"]).pack(side="right")
            tk.Button(row, text="-", command=lambda x=it: self.change_qty(x, -1), width=3,
                      bg=THEMES[current_theme]["button_bg"],
                      fg=THEMES[current_theme]["button_fg"]).pack(side="right")

        tk.Label(self.right, text=f"Total: ₹{subtotal}", bg=THEMES[current_theme]["bg"],
                 fg=THEMES[current_theme]["fg"], font=("Arial", 13, "bold")).pack(pady=10)
        button(self.right, "Checkout", lambda: self.checkout(subtotal)).pack()

    def change_qty(self, item, d):
        item["qty"] += d
        if item["qty"] <= 0:
            self.cart.remove(item)
        self.show_cart()

    def checkout(self, subtotal):
        if len(self.cart) == 0:
            messagebox.showwarning("Empty", "Your cart is empty.")
            return

        pop = tk.Toplevel(self.master)
        pop.title("Checkout")
        pop.geometry("420x320")
        pop.configure(bg=THEMES[current_theme]["bg"])

        tk.Label(pop, text="Enter Delivery Address:", bg=THEMES[current_theme]["bg"],
                 fg=THEMES[current_theme]["fg"]).pack(pady=5)
        addr = tk.Text(pop, height=4, width=44)
        addr.pack()

        cframe = tk.Frame(pop, bg=THEMES[current_theme]["bg"])
        cframe.pack(pady=8)
        tk.Label(cframe, text="Coupon Code:", bg=THEMES[current_theme]["bg"],
                 fg=THEMES[current_theme]["fg"]).pack(side="left", padx=(0, 5))
        coupon_entry = tk.Entry(cframe, width=18)
        coupon_entry.pack(side="left", padx=(0, 5))

        applied_lbl = tk.Label(pop, text="", bg=THEMES[current_theme]["bg"], fg=THEMES[current_theme]["fg"])
        applied_lbl.pack()

        total_lbl = tk.Label(pop, text=f"Subtotal: ₹{subtotal}", bg=THEMES[current_theme]["bg"],
                             fg=THEMES[current_theme]["fg"], font=("Arial", 11, "bold"))
        total_lbl.pack(pady=(5, 2))

        calc = {"final": subtotal, "discount": 0.0}

        def apply_coupon():
            code = coupon_entry.get().strip()
            final, disc = calculate_discounted_total(subtotal, code)
            calc["final"], calc["discount"] = final, disc
            if code and disc > 0:
                applied_lbl.config(text=f"Applied {code}: discount ₹{disc:.2f}")
            elif code and disc == 0:
                applied_lbl.config(text="Invalid code.")
            else:
                applied_lbl.config(text="")
            total_lbl.config(text=f"Subtotal: ₹{subtotal}   Final: ₹{final:.2f}")

        tk.Button(cframe, text="Apply", command=apply_coupon,
                  bg=THEMES[current_theme]["button_bg"],
                  fg=THEMES[current_theme]["button_fg"]).pack(side="left")

        def confirm():
            address = addr.get("1.0", tk.END).strip()
            if address == "":
                messagebox.showwarning("Input", "Please enter address.")
                return
            eta = int(np.random.randint(10, 45))
            messagebox.showinfo(
                "Order Placed",
                f"Final: ₹{calc['final']:.2f}\nDiscount: ₹{calc['discount']:.2f}\nETA: {eta} mins\nDeliver to:\n{address}"
            )
            self.cart = []
            pop.destroy()
            self.show_welcome()

        button(pop, "Confirm Order", confirm).pack(pady=10)

    # ====== Ratings Popup with Random Pie ======
    def open_ratings_popup(self):
        idx = self.current_rest_idx
        if idx is None:
            messagebox.showinfo("Ratings", "Select a restaurant first.")
            return

        if idx not in random_ratings_cache:
            random_ratings_cache[idx] = random_rating_counts()
        ratings = random_ratings_cache[idx]

        rp = tk.Toplevel(self.master)
        rp.title("Ratings")
        rp.geometry("520x420")
        rp.configure(bg=THEMES[current_theme]["bg"])

        top = tk.Frame(rp, bg=THEMES[current_theme]["bg"])
        top.pack(fill="x", pady=6)
        tk.Label(top, text="Auto-generated ratings distribution (1–5 stars):",
                 bg=THEMES[current_theme]["bg"], fg=THEMES[current_theme]["fg"]).pack(side="left", padx=(6, 6))

        def regenerate():
            random_ratings_cache[idx] = random_rating_counts()
            self.render_pie(ax, fig, canvas, random_ratings_cache[idx])

        tk.Button(
            top, text="Regenerate",
            command=regenerate,
            bg=THEMES[current_theme]["button_bg"],
            fg=THEMES[current_theme]["button_fg"]
        ).pack(side="left", padx=8)

        chart_frame = tk.Frame(rp, bg=THEMES[current_theme]["bg"])
        chart_frame.pack(fill="both", expand=True, padx=6, pady=6)

        fig = Figure(figsize=(5.0, 3.8), dpi=100)
        ax = fig.add_subplot(111)
        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True)

        self.render_pie(ax, fig, canvas, ratings)

    def render_pie(self, ax, fig, canvas, ratings):
        ax.clear()
        labels = ["1", "2", "3", "4", "5"]
        values = [ratings.get(i, 0) for i in [1, 2, 3, 4, 5]]
        total = sum(values)
        if total == 0:
            ax.text(0.5, 0.5, "No ratings yet", ha="center", va="center", fontsize=12)
            ax.axis("off")
        else:
            ax.pie(
                values, labels=labels,
                autopct=lambda p: f"{int(round(p * total / 100))}",
                startangle=90, counterclock=False
            )
            ax.axis("equal")
            ax.set_title("Ratings count per star (1–5)")
        fig.canvas.draw_idle()

# ====== Restaurant Data ======
restaurants = [
    {"name": "Red Pepper Diner", "cuisine": "Indian",
     "menu": [{"name": "Butter Chicken", "price": 220},
              {"name": "Paneer Tikka", "price": 180},
              {"name": "Dal Makhani", "price": 160},
              {"name": "Garlic Naan", "price": 40},
              {"name": "Veg Biryani", "price": 190}]},
    {"name": "Sizzle Street", "cuisine": "Chinese",
     "menu": [{"name": "Noodles", "price": 150},
              {"name": "Spring Rolls", "price": 90},
              {"name": "Manchurian", "price": 170},
              {"name": "Fried Rice", "price": 140},
              {"name": "Chilli Paneer", "price": 190}]},
    {"name": "La Pizzeria", "cuisine": "Italian",
     "menu": [{"name": "Margherita Pizza", "price": 299},
              {"name": "Farmhouse Pizza", "price": 399},
              {"name": "Pesto Pasta", "price": 329},
              {"name": "Arrabbiata Pasta", "price": 299},
              {"name": "Garlic Bread", "price": 129}]},
    {"name": "Taco Loco", "cuisine": "Mexican",
     "menu": [{"name": "Veg Tacos", "price": 199},
              {"name": "Bean Burrito", "price": 219},
              {"name": "Quesadilla", "price": 239},
              {"name": "Nachos", "price": 149},
              {"name": "Churros", "price": 129}]},
    {"name": "Sushi Zen", "cuisine": "Japanese",
     "menu": [{"name": "Veg Sushi Roll", "price": 249},
              {"name": "Miso Soup", "price": 129},
              {"name": "Tempura Veg", "price": 269},
              {"name": "Ramen", "price": 289},
              {"name": "Edamame", "price": 149}]},
    {"name": "Burger Barn", "cuisine": "American",
     "menu": [{"name": "Classic Veg Burger", "price": 159},
              {"name": "Cheese Burger", "price": 179},
              {"name": "Fries", "price": 89},
              {"name": "Onion Rings", "price": 99},
              {"name": "Milkshake", "price": 149}]},
    {"name": "Spice Route", "cuisine": "Thai",
     "menu": [{"name": "Green Curry", "price": 259},
              {"name": "Red Curry", "price": 259},
              {"name": "Pad Thai", "price": 239},
              {"name": "Tom Yum Soup", "price": 169},
              {"name": "Sticky Rice", "price": 119}]},
    {"name": "Kebab House", "cuisine": "Middle Eastern",
     "menu": [{"name": "Falafel Wrap", "price": 169},
              {"name": "Hummus & Pita", "price": 139},
              {"name": "Paneer Kebab", "price": 219},
              {"name": "Shawarma", "price": 209},
              {"name": "Baklava", "price": 149}]},
    {"name": "Curry Leaf", "cuisine": "South Indian",
     "menu": [{"name": "Masala Dosa", "price": 129},
              {"name": "Idli Sambar", "price": 99},
              {"name": "Medu Vada", "price": 99},
              {"name": "Pongal", "price": 109},
              {"name": "Filter Coffee", "price": 69}]},
    {"name": "Bengal Bite", "cuisine": "Bengali",
     "menu": [{"name": "Veg Chop", "price": 79},
              {"name": "Luchi & Cholar Dal", "price": 129},
              {"name": "Aloo Posto", "price": 149},
              {"name": "Misti Doi", "price": 89},
              {"name": "Roshogolla", "price": 99}]}
]

def open_main_app(username):
    root = tk.Tk()
    MainApp(root, username)
    root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()



'''FOOD10 → 10% off

TRY20 → 20% off

SAVE50 → flat ₹50 off

DINNER30 → 30% off (max ₹100)

TOMATO5 → 5% off

'''



''' "FOOD10": {"percent": 0.10, "flat": 0.0, "cap": None},
    "SAVE50": {"percent": 0.0, "flat": 50.0, "cap": None},
    "DINNER30": {"percent": 0.30, "flat": 0.0, "cap": 100.0}
'''