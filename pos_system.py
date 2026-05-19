import json
import os
from datetime import datetime

# ============================================================
# Simple POS System — Python Project
# ============================================================

PRODUCTS_FILE = "products.json"
SALES_FILE    = "sales.json"


# ============================================================
# FILE HELPERS
# ============================================================

def load_json(filename):
    """Load data from a JSON file. Returns an empty list if file not found."""
    if not os.path.exists(filename):
        return []
    with open(filename, "r") as f:
        return json.load(f)


def save_json(filename, data):
    """Save data to a JSON file."""
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)


# ============================================================
# PRODUCT MANAGEMENT
# ============================================================

def get_all_products():
    """Return all products from the products file."""
    return load_json(PRODUCTS_FILE)


def find_product_by_id(product_id):
    """Search for a product by its ID. Returns the product or None."""
    products = get_all_products()
    for p in products:
        if p["id"] == product_id:
            return p
    return None


def generate_product_id(products):
    """Generate a new unique product ID."""
    if not products:
        return 1
    return max(p["id"] for p in products) + 1


def add_product():
    """Add a new product to the inventory."""
    print("\n  --- Add New Product ---")
    products = get_all_products()

    name = input("  Product Name: ").strip()
    if not name:
        print("  [!] Name cannot be empty.")
        return

    # Check for duplicate name
    if any(p["name"].lower() == name.lower() for p in products):
        print("  [!] A product with this name already exists.")
        return

    try:
        price = float(input("  Price ($): "))
        if price <= 0:
            raise ValueError
    except ValueError:
        print("  [!] Invalid price. Enter a positive number.")
        return

    try:
        stock = int(input("  Stock Quantity: "))
        if stock < 0:
            raise ValueError
    except ValueError:
        print("  [!] Invalid quantity. Enter a non-negative integer.")
        return

    new_product = {
        "id":    generate_product_id(products),
        "name":  name,
        "price": price,
        "stock": stock
    }
    products.append(new_product)
    save_json(PRODUCTS_FILE, products)

    print(f"  [✔] Product '{name}' added successfully! (ID: {new_product['id']})")


def view_products():
    """Display all products in a formatted table."""
    products = get_all_products()

    if not products:
        print("\n  [Info] No products found. Add some first!")
        return

    print("\n  " + "-" * 55)
    print(f"  {'ID':<5} {'Name':<22} {'Price':>9} {'Stock':>8}")
    print("  " + "-" * 55)
    for p in products:
        stock_display = str(p["stock"]) if p["stock"] > 0 else "Out of Stock"
        print(f"  {p['id']:<5} {p['name']:<22} ${p['price']:>8.2f} {stock_display:>8}")
    print("  " + "-" * 55)


def edit_product():
    """Update the price or stock of an existing product."""
    view_products()
    products = get_all_products()
    if not products:
        return

    try:
        pid = int(input("\n  Enter Product ID to edit: "))
    except ValueError:
        print("  [!] Invalid ID.")
        return

    product = find_product_by_id(pid)
    if not product:
        print("  [!] Product not found.")
        return

    print(f"\n  Editing: {product['name']} | Price: ${product['price']:.2f} | Stock: {product['stock']}")
    print("  (Press Enter to keep current value)")

    new_price = input(f"  New Price (current: ${product['price']:.2f}): ").strip()
    new_stock = input(f"  New Stock (current: {product['stock']}): ").strip()

    for p in products:
        if p["id"] == pid:
            if new_price:
                try:
                    p["price"] = float(new_price)
                except ValueError:
                    print("  [!] Invalid price, kept original.")
            if new_stock:
                try:
                    p["stock"] = int(new_stock)
                except ValueError:
                    print("  [!] Invalid stock, kept original.")
            break

    save_json(PRODUCTS_FILE, products)
    print("  [✔] Product updated successfully!")


def delete_product():
    """Remove a product from inventory."""
    view_products()
    products = get_all_products()
    if not products:
        return

    try:
        pid = int(input("\n  Enter Product ID to delete: "))
    except ValueError:
        print("  [!] Invalid ID.")
        return

    product = find_product_by_id(pid)
    if not product:
        print("  [!] Product not found.")
        return

    confirm = input(f"  Delete '{product['name']}'? (yes/no): ").strip().lower()
    if confirm != "yes":
        print("  [Cancelled]")
        return

    products = [p for p in products if p["id"] != pid]
    save_json(PRODUCTS_FILE, products)
    print("  [✔] Product deleted.")


# ============================================================
# SALES / CHECKOUT
# ============================================================

def new_sale():
    """Start a new sale — add items to cart and generate a receipt."""
    products = get_all_products()
    if not products:
        print("\n  [!] No products available. Add products first.")
        return

    cart = []   # List of {product, quantity}

    print("\n  --- New Sale ---")
    print("  Type product ID to add it to the cart. Type 'done' to checkout.\n")

    while True:
        view_products()
        choice = input("\n  Product ID (or 'done'): ").strip().lower()

        if choice == "done":
            if not cart:
                print("  [!] Cart is empty. Sale cancelled.")
                return
            break

        try:
            pid = int(choice)
        except ValueError:
            print("  [!] Invalid ID.")
            continue

        product = find_product_by_id(pid)
        if not product:
            print("  [!] Product not found.")
            continue
        if product["stock"] == 0:
            print(f"  [!] '{product['name']}' is out of stock.")
            continue

        try:
            qty = int(input(f"  Quantity for '{product['name']}' (available: {product['stock']}): "))
            if qty <= 0:
                raise ValueError
        except ValueError:
            print("  [!] Invalid quantity.")
            continue

        if qty > product["stock"]:
            print(f"  [!] Not enough stock. Only {product['stock']} available.")
            continue

        # Check if item already in cart
        existing = next((item for item in cart if item["id"] == pid), None)
        if existing:
            existing["quantity"] += qty
        else:
            cart.append({"id": pid, "name": product["name"], "price": product["price"], "quantity": qty})

        print(f"  [✔] Added {qty}x {product['name']} to cart.")

    # ---- Checkout ----
    print_receipt(cart)
    finalize_sale(cart, products)


def print_receipt(cart):
    """Print the formatted sale receipt."""
    now   = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total = sum(item["price"] * item["quantity"] for item in cart)

    print("\n")
    print("  " + "=" * 45)
    print("          🏪  SALES RECEIPT")
    print("  " + "=" * 45)
    print(f"  Date: {now}")
    print("  " + "-" * 45)
    print(f"  {'Item':<20} {'Qty':>4} {'Unit':>8} {'Total':>9}")
    print("  " + "-" * 45)

    for item in cart:
        line_total = item["price"] * item["quantity"]
        print(f"  {item['name']:<20} {item['quantity']:>4} ${item['price']:>7.2f} ${line_total:>8.2f}")

    print("  " + "-" * 45)
    print(f"  {'TOTAL':>35}: ${total:>8.2f}")

    # Ask for cash payment
    try:
        cash = float(input(f"\n  Cash received ($): "))
        if cash >= total:
            change = cash - total
            print(f"  Change: ${change:.2f}")
        else:
            print("  [!] Insufficient cash. Please try again.")
    except ValueError:
        pass

    print("  " + "=" * 45)
    print("       Thank you! Come again! 😊")
    print("  " + "=" * 45 + "\n")


def finalize_sale(cart, products):
    """Deduct sold quantities from stock and save the sale record."""
    # Update stock
    for item in cart:
        for p in products:
            if p["id"] == item["id"]:
                p["stock"] -= item["quantity"]
                break
    save_json(PRODUCTS_FILE, products)

    # Save the sale record
    sales = load_json(SALES_FILE)
    total = sum(item["price"] * item["quantity"] for item in cart)
    sale_record = {
        "date":  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "items": cart,
        "total": round(total, 2)
    }
    sales.append(sale_record)
    save_json(SALES_FILE, sales)
    print("  [✔] Sale saved to history.")


# ============================================================
# SALES HISTORY
# ============================================================

def view_sales_history():
    """Display a summary of all past sales."""
    sales = load_json(SALES_FILE)
    if not sales:
        print("\n  [Info] No sales history found.")
        return

    print("\n  --- Sales History ---")
    grand_total = 0
    for i, sale in enumerate(sales, 1):
        print(f"\n  Sale #{i} | {sale['date']} | Total: ${sale['total']:.2f}")
        for item in sale["items"]:
            print(f"    - {item['name']} x{item['quantity']} @ ${item['price']:.2f}")
        grand_total += sale["total"]

    print("\n  " + "-" * 35)
    print(f"  All-time Revenue: ${grand_total:.2f}")
    print("  " + "-" * 35)


# ============================================================
# MENUS
# ============================================================

def products_menu():
    """Sub-menu for managing products."""
    while True:
        print("\n  --- Products Menu ---")
        print("  1. View Products")
        print("  2. Add Product")
        print("  3. Edit Product")
        print("  4. Delete Product")
        print("  5. Back")
        choice = input("  Choose: ").strip()

        if   choice == "1": view_products()
        elif choice == "2": add_product()
        elif choice == "3": edit_product()
        elif choice == "4": delete_product()
        elif choice == "5": break
        else: print("  [!] Invalid option.")


def main_menu():
    """Main menu of the POS system."""
    while True:
        print("\n" + "=" * 40)
        print("      🏪  Simple POS System")
        print("=" * 40)
        print("  1. New Sale")
        print("  2. Manage Products")
        print("  3. Sales History")
        print("  4. Exit")
        print("=" * 40)
        choice = input("  Choose: ").strip()

        if   choice == "1": new_sale()
        elif choice == "2": products_menu()
        elif choice == "3": view_sales_history()
        elif choice == "4":
            print("\n  Goodbye! 👋\n")
            break
        else:
            print("  [!] Invalid option. Choose 1-4.")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    print("\n  Welcome to the Simple POS System!")
    main_menu()
