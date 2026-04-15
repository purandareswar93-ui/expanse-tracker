## Installation & Setup Guide

### Prerequisites
- Python 3.7+
- pip (Python package manager)
- Virtual environment (recommended)

### Step 1: Clone the Repository
```bash
git clone https://github.com/purandareswar93-ui/expanse-tracker.git
cd expanse-tracker
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Initialize Database
The database will auto-initialize on first app run.

### Step 5: Run the Application
```bash
python app.py
```

The app will be available at: **http://localhost:5000**

### Step 6: Login with Demo Account
- **Email:** admin@spendsmart.com
- **Password:** admin123

### Step 7: Create Your Own Account
Click "Register" on the landing page to create a new account.

## Features

### User Dashboard
- View account balance
- Track income and expenses
- See spending trends
- Manage multiple wallets

### Transaction Management
- Add income and expense transactions
- Categorize transactions
- Search and filter transactions
- Edit or delete transactions

### Wallet Management
- Create multiple wallets (Cash, Bank, Card)
- Set initial balance
- Track balance changes
- Color-coded wallets

### Budgeting
- Set monthly/weekly/yearly budgets
- Track spending against budgets
- Get alerts at 80% and 90% of limit
- Visual progress indicators

### Analytics
- View spending charts by category
- 6-month financial trends
- Monthly income vs expenses
- Export-ready visualizations

### Admin Panel
- View all platform statistics
- Manage users
- Monitor user activity
- Platform-wide analytics

## Troubleshooting

### Port Already in Use
If port 5000 is already in use:
```bash
python app.py --port 5001
```

### Database Issues
Delete `spendsmart.db` and restart the app:
```bash
rm spendsmart.db
python app.py
```

### Virtual Environment Not Activating
Try using absolute path:
```bash
source /full/path/to/venv/bin/activate
```

## Project Structure
```
expanse-tracker/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── spendsmart.db         # SQLite database (auto-created)
├── templates/            # HTML templates
│   ├── base.html        # Base layout
│   ├── dashboard.html   # User dashboard
│   ├── transactions.html # Transaction management
│   ├── wallets.html     # Wallet management
│   ├── budgets.html     # Budget management
│   ├── analytics.html   # Analytics
│   ├── login.html       # Login
│   ├── register.html    # Registration
│   ├── settings.html    # User settings
│   ├── home.html        # Landing page
│   └── admin/           # Admin templates
│       ├── dashboard.html
│       ├── users.html
│       ├── user_detail.html
│       └── analytics.html
├── README.md            # Project overview
├── .gitignore          # Git configuration
└── LICENSE             # MIT License
```

## Contributing
See CONTRIBUTING.md for guidelines.

## License
This project is licensed under the MIT License - see LICENSE file for details.
