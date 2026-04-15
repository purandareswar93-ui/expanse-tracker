# SpendSmart - Admin Panel Guide

## 🔐 Admin Access

### Default Admin Account
- **Email:** `admin@spendsmart.com`
- **Password:** `admin123`

> ⚠️ **Important:** Change the default admin password immediately after your first login!

---

## 📊 Admin Panel Overview

The admin panel provides comprehensive platform management and monitoring capabilities. After logging in with an admin account, you'll have access to the following sections:

### 1. **Admin Dashboard** (`/admin`)
The main hub for platform-wide monitoring and analytics.

#### Key Metrics:
- **Total Users:** Count of registered platform users
- **Total Transactions:** Number of transactions across all users
- **Platform Volume:** Aggregated financial activity
- **Average Expense:** Mean spending amount per transaction
- **Active Users:** Count of users with active accounts

#### Features:
- User Registration Trends (Last 30 days)
- Recently Joined Users List
- Top Spenders Ranking
- Global Category Breakdown

---

### 2. **User Management** (`/admin/users`)
Manage all user accounts on the platform.

#### Search & Filter:
- Search users by name or email
- View user profiles with comprehensive data

#### User Information Display:
- User avatar and name
- Email address
- Transaction count
- Total spent amount
- Total earned amount
- Account join date
- Account status (Active/Banned)

#### User Actions:

**View Details** → Access detailed user profile
- User's transaction history (last 20 transactions)
- User's wallet information
- User's financial summary (income, expenses, transaction count)

**Toggle Active Status** → Activate or deactivate user accounts
- Banned users cannot log in
- Changes take effect immediately

**Delete User** → Permanently remove user account
- Deletes all associated data (transactions, wallets, budgets)
- Cannot be undone

---

### 3. **User Detail View** (`/admin/users/<user_id>`)
Comprehensive view of individual user data.

#### Information Provided:
- User profile (name, email, join date, status)
- Account statistics (total income, expenses, transaction count)
- List of wallets and their balances
- Recent transactions with categories and amounts
- Account activity history

#### Actions Available:
- View complete transaction history
- Monitor wallet balances
- Track user's financial behavior
- Manage user account status

---

### 4. **Platform Analytics** (`/admin/analytics`)
Deep insights into platform-wide financial trends and patterns.

#### Global Statistics:
- **Active Spenders:** Count of users with at least one transaction
- **Total Platform Volume:** Sum of all income and expenses
- **Average Transaction:** Mean spending per transaction
- **Unique Categories:** Distribution of spending across categories

#### Analytics Charts:

**Transaction Volume By Month**
- Historical transaction count trends
- User activity patterns
- Platform growth metrics

**Popular Expense Categories**
- Top spending categories
- Category contribution to total expenses
- User spending distribution

**Monthly Activity Report**
- Transaction count per month
- Active users per month
- Income vs. Expense breakdown by month
- Historical trends

---

## 🔧 Admin Capabilities

### User Management
- ✅ View all users and their activity
- ✅ Search user accounts
- ✅ View detailed user profiles
- ✅ Deactivate/Activate user accounts
- ✅ Delete user accounts permanently
- ✅ Monitor user transactions and wallets

### Platform Analytics
- ✅ View global financial statistics
- ✅ Track platform growth
- ✅ Monitor transaction trends
- ✅ Analyze spending patterns
- ✅ View category popularity

### Dashboard
- ✅ Platform overview metrics
- ✅ User registration trends
- ✅ Top spenders ranking
- ✅ Category breakdown

---

## 📋 Navigation

### Admin-Specific Navigation
When logged in as admin, additional menu items appear in the sidebar:

```
ADMIN (Section Header)
├── Admin Panel → Main dashboard with KPIs and trends
├── Manage Users → User account management and search
└── Platform Analytics → Global financial analytics
```

These are in addition to standard user features:
- Dashboard
- Transactions
- Wallets
- Budgets
- Analytics

---

## ⚙️ Security Best Practices

### Admin Account Security
1. **Change Default Password:** Immediately update `admin123` to a strong password
2. **Secure Access:** Keep admin credentials private and secure
3. **Regular Monitoring:** Check admin activity logs regularly
4. **Session Management:** Log out when not actively using admin features
5. **Account Status:** Regularly review user accounts for suspicious activity

### Data Safety
- ⚠️ User deletion is permanent and irreversible
- ⚠️ All associated data (transactions, wallets) is deleted with the user
- Deactivation (marking as inactive) is reversible
- Use deactivation for suspicious accounts instead of immediate deletion

---

## 🚀 Quick Start

### Accessing Admin Panel
1. Go to `http://localhost:5000/login`
2. Enter credentials:
   - Email: `admin@spendsmart.com`
   - Password: `admin123` (or your updated password)
3. You'll be automatically redirected to `/admin` dashboard

### Common Tasks

**View Platform Statistics**
1. Go to Admin Panel
2. Check the stat cards at the top
3. Review charts for trends

**Find a Specific User**
1. Go to Manage Users
2. Enter user's name or email in search box
3. Click "Search Users"

**Check User Activity**
1. Go to Manage Users
2. Click "View Details" on a user
3. Review their recent transactions and wallets

**Monitor Platform Growth**
1. Go to Platform Analytics
2. Check monthly activity trends
3. Review category distribution

---

## 📞 Support

For issues or questions about the admin panel:
1. Check the main README.md for general information
2. Review this guide for specific admin features
3. Check application logs for error details

---

## 📝 Admin Panel Checklist

- [ ] Changed default admin password from `admin123`
- [ ] Reviewed user accounts for suspicious activity
- [ ] Monitored platform analytics regularly
- [ ] Deleted or deactivated any inactive accounts
- [ ] Backed up database regularly
- [ ] Reviewed security settings

