from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path(__file__).with_name("restaurant.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
        count = conn.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0]
        if count == 0:
            sample = [
                ("Veg Burger", "Crispy vegetable patty with fresh vegetables", 99, "Main Course"),
                ("Chicken Burger", "Grilled chicken burger with house sauce", 149, "Main Course"),
                ("Margherita Pizza", "Classic cheese and tomato pizza", 199, "Pizza"),
                ("French Fries", "Golden, crispy salted fries", 79, "Sides"),
                ("Paneer Wrap", "Spiced paneer with fresh salad", 129, "Main Course"),
                ("Cold Coffee", "Chilled creamy coffee", 89, "Drinks"),
                ("Chocolate Brownie", "Warm chocolate brownie", 99, "Dessert"),
            ]
            conn.executemany(
                "INSERT INTO menu_items (name, description, price, category) VALUES (?, ?, ?, ?)",
                sample
            )

@app.route("/")
def index():
    with get_db() as conn:
        items = conn.execute("SELECT * FROM menu_items ORDER BY category, name").fetchall()
    cart = session.get("cart", {})
    cart_count = sum(int(qty) for qty in cart.values())
    return render_template("index.html", items=items, cart_count=cart_count)

@app.post("/add/<int:item_id>")
def add_to_cart(item_id):
    with get_db() as conn:
        item = conn.execute("SELECT id FROM menu_items WHERE id = ?", (item_id,)).fetchone()
    if not item:
        flash("That menu item is not available.", "error")
        return redirect(url_for("index"))
    cart = session.get("cart", {})
    key = str(item_id)
    cart[key] = int(cart.get(key, 0)) + 1
    session["cart"] = cart
    flash("Item added to your cart.", "success")
    return redirect(url_for("index"))

@app.route("/cart")
def view_cart():
    cart = session.get("cart", {})
    rows, total = [], 0
    if cart:
        ids = [int(key) for key in cart]
        placeholders = ",".join("?" for _ in ids)
        with get_db() as conn:
            items = conn.execute(
                f"SELECT * FROM menu_items WHERE id IN ({placeholders})", ids
            ).fetchall()
        for item in items:
            qty = int(cart[str(item["id"])])
            subtotal = item["price"] * qty
            total += subtotal
            rows.append({"item": item, "qty": qty, "subtotal": subtotal})
    return render_template("cart.html", rows=rows, total=total)

@app.post("/update-cart")
def update_cart():
    cart = session.get("cart", {})
    for key in list(cart):
        try:
            qty = int(request.form.get(f"qty_{key}", 0))
        except ValueError:
            qty = 0
        if qty <= 0:
            cart.pop(key, None)
        else:
            cart[key] = min(qty, 20)
    session["cart"] = cart
    return redirect(url_for("view_cart"))

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart = session.get("cart", {})
    if not cart:
        flash("Your cart is empty.", "error")
        return redirect(url_for("index"))

    ids = [int(key) for key in cart]
    placeholders = ",".join("?" for _ in ids)
    with get_db() as conn:
        items = conn.execute(f"SELECT * FROM menu_items WHERE id IN ({placeholders})", ids).fetchall()
        total = sum(item["price"] * int(cart[str(item["id"])]) for item in items)

        if request.method == "POST":
            name = request.form.get("customer_name", "").strip()
            phone = request.form.get("phone", "").strip()
            address = request.form.get("address", "").strip()
            if not name or not phone or not address:
                flash("Please fill in all delivery details.", "error")
                return render_template("checkout.html", total=total)
            cur = conn.execute(
                "INSERT INTO orders (customer_name, phone, address, total) VALUES (?, ?, ?, ?)",
                (name, phone, address, total)
            )
            order_id = cur.lastrowid
            for item in items:
                qty = int(cart[str(item["id"])])
                conn.execute(
                    "INSERT INTO order_items (order_id, menu_item_id, item_name, quantity, unit_price) VALUES (?, ?, ?, ?, ?)",
                    (order_id, item["id"], item["name"], qty, item["price"])
                )
            conn.commit()
            session["cart"] = {}
            return render_template("success.html", order_id=order_id, total=total)

    return render_template("checkout.html", total=total)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
