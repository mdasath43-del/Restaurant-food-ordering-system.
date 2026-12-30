# Restaurant Food Ordering System

A beginner-friendly restaurant ordering website built with Python Flask, HTML, CSS and SQLite.

## Features
- View a sample restaurant menu
- Add menu items to a cart
- Update quantities or remove items
- Enter delivery details and place an order
- Save orders and order items in an SQLite database

## Run in VS Code
1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open the VS Code terminal in this folder.
4. Create and activate a virtual environment (optional but recommended):

   Windows:
   ```powershell
   py -m venv .venv
   .venv\\Scripts\\activate
   ```

5. Install Flask:
   ```powershell
   pip install -r requirements.txt
   ```
6. Start the website:
   ```powershell
   python app.py
   ```
7. Open http://127.0.0.1:5000 in your browser.

The `restaurant.db` database is created automatically the first time the app starts.

## Database
- `menu_items`: food menu
- `orders`: customer and delivery details
- `order_items`: items belonging to each order

This is a learning/demo project. Before deploying publicly, change the Flask secret key, turn off debug mode, validate phone numbers more strictly, and add authentication and payment integration if needed.
