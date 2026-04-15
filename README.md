# SpendSmart — Full-Stack Personal Finance Tracker

SpendSmart is a comprehensive, full-stack expense tracking application built with Flask and SQLite. It features a premium, dark-themed UI inspired by Spendee and provides both user-facing financial tools and a robust admin monitoring system.

## 🚀 Getting Started

### 1. Install Dependencies
Ensure you have Python installed, then run:
```bash
pip install -r requirements.txt
```

### 2. Run the Application
Start the Flask development server:
```bash
python app.py
```
The app will be available at: **http://localhost:5000**

## 🔐 Credentials

### Admin Account
- **Email:** admin@spendsmart.com
- **Password:** admin123
- **Access:** Available after login → Redirects to `/admin`
- **Documentation:** See [ADMIN_GUIDE.md](ADMIN_GUIDE.md) for comprehensive admin features

### User Accounts
You can create a new user account through the "Register" page on the landing screen.

## ✨ Features

- **Premium Landing Page:** Stunning hero section with mock dashboard previews.
- **Authentication:** Secure login and registration with session management.
- **Smart Dashboard:** Comprehensive overview for users (Balance, Trends, Recent Txns).
- **Transaction Management:** Full CRUD for expenses and income with filtering and search.
- **Multi-Wallet Support:** Manage cash, banks, and credit cards with custom themes.
- **Budgeting:** Set category-specific limits with visual goal tracking and warning alerts.
- **Analytics:** Data-rich charts using Chart.js for deep insights into spending habits.
- **Admin Panel:** Platform-wide monitoring including user management and global analytics.
  - User Account Management (view, search, activate/deactivate, delete)
  - Platform Analytics (transactions, spending trends, category analysis)
  - User Activity Monitoring (transaction history, wallet tracking)
  - Registration Trends and User Rankings

## �‍💼 Admin Panel Overview

The admin panel provides comprehensive platform management and monitoring. Access it by logging in as admin:

### Admin Dashboard (`/admin`)
- **Platform Overview:** Total users, transactions, platform volume, average expenses
- **User Registration Trends:** 30-day growth visualization
- **Top Spenders:** User rankings by transaction count and spending
- **Category Breakdown:** Global spending distribution across categories
- **Quick Actions:** Manage all users, view platform analytics

### User Management (`/admin/users`)
- **User Search:** Find users by name or email
- **User Information:** View transaction counts, spending patterns, join date
- **User Actions:**
  - View detailed user profile and activity
  - Activate/Deactivate accounts
  - Delete user accounts permanently
- **User Details:** Access transaction history, wallets, and financial summary

### Platform Analytics (`/admin/analytics`)
- **Global Statistics:** Active spenders, total volume, average transactions
- **Monthly Trends:** Transaction volume and user activity over time
- **Category Analysis:** Popular spending categories and distribution
- **Growth Metrics:** Platform-wide financial insights

For detailed admin instructions, see [ADMIN_GUIDE.md](ADMIN_GUIDE.md)

## �🛠 Tech Stack
- **Backend:** Python / Flask
- **Database:** SQLite (WAL mode enabled)
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla)
- **Icons:** FontAwesome 6
- **Charts:** Chart.js
- **Fonts:** Inter (Google Fonts)

---
*Created as a full-stack prototype.*
