# Tomato-Offline-delivery-system

# Tomato - Food Ordering App

Tomato is a desktop food ordering application built with Python. It provides a graphical interface for user registration and login, restaurant browsing, cart management, coupon application, order checkout, and restaurant rating visualization.

## Features

### Authentication
- User registration
- User login
- MySQL-based credential storage and validation

### Restaurant Browsing
- Browse a list of restaurants
- View cuisine type for each restaurant
- Open restaurant-specific menus dynamically

### Menu and Cart System
- Add menu items to cart
- Increase or decrease item quantity
- Automatic subtotal calculation
- Empty-cart handling

### Checkout Flow
- Enter delivery address
- Apply coupon codes
- View final payable amount
- Display discount amount and estimated delivery time

### Coupon Support
Supported coupons include:
- FOOD10 — 10% off
- TRY20 — 20% off
- SAVE50 — flat ₹50 off
- DINNER30 — 30% off with a maximum discount of ₹100
- TOMATO5 — 5% off

### Ratings Visualization
- Opens a ratings popup for each restaurant
- Displays an interactive pie chart
- Uses randomly generated rating distribution
- Supports regeneration of ratings data

### Theme Switching
- Light theme
- Dark theme
- One-click theme toggle across the UI

## Tech Stack

- Python
- Tkinter
- MySQL Connector
- NumPy
- Matplotlib

## Project Structure

```text
tomato-app/
├── main.py
├── README.md
└── requirements.txt
