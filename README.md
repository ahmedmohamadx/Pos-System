# 🏪 Simple POS System

A command-line **Point of Sale (POS) System** built with Python. Manage your inventory, process sales, and view revenue history — all saved locally in JSON files.

## Features
- ✅ **Add / Edit / Delete** products with name, price & stock
- ✅ **New Sale** — add multiple items to cart and checkout
- ✅ **Printed Receipt** with itemized list, total, and change calculator
- ✅ **Auto Stock Update** after each sale
- ✅ **Sales History** with all-time revenue summary
- ✅ **JSON Storage** — no external database needed

## How to Run

> No external libraries needed! Uses Python standard library only.

```bash
python pos_system.py
```

## Example Receipt
```
  =============================================
           🏪  SALES RECEIPT
  =============================================
  Date: 2025-05-19 22:30:00
  ---------------------------------------------
  Item                  Qty     Unit     Total
  ---------------------------------------------
  Pepsi                   2    $1.50     $3.00
  Chips                   1    $2.00     $2.00
  ---------------------------------------------
                                TOTAL:    $5.00
  Cash received ($): 10
  Change: $5.00
  =============================================
       Thank you! Come again! 😊
  =============================================
```

## Project Structure
```
pos-system-py/
│
├── pos_system.py     # Main application
├── products.json     # Auto-generated — product inventory
└── sales.json        # Auto-generated — sales history
```

## Concepts Used
- Functions & Modular Design
- JSON File Handling (`json`, `os`)
- CRUD Operations (Create, Read, Update, Delete)
- Shopping Cart Logic
- Receipt Formatting
- Date & Time (`datetime`)
- Input Validation
