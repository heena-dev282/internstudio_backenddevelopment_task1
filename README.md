# Finance & Expense Management API

## 1. Project Overview
This project is a Finance and Expense Management API developed using Python, Flask and SQLite. It helps users manage their income and expenses.

## 2. Technologies Used
- Python
- Flask
- SQLite Database
- Postman
- VS Code

## 3. Features
- User Registration
- User Login and Logout
- Add Income
- Add Expense
- View Income
- View Expenses
- View All Transactions
- Update Expense
- Delete Expense
- Financial Summary
- Monthly Report
- Token-based Authentication

## 4. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /register | Register user |
| POST | /login | Login user |
| POST | /logout | Logout user |
| POST | /add-expense | Add expense |
| POST | /add-income | Add income |
| GET | /expenses | View expenses |
| GET | /income | View income |
| GET | /transactions | View transactions |
| PUT | /update-expense/<id> | Update expense |
| DELETE | /delete-expense/<id> | Delete expense |
| GET | /summary | View financial summary |
| GET | /monthly-report?month=2026-11 | Monthly report |

## 5. Database
The project uses SQLite database.

Tables:
- Users
- Transactions

## 6. How to Run the Project

1. Install Python.
2. Install Flask using:

   python -m pip install flask

3. Open the project folder in VS Code.
4. Run:

   python app.py

5. Open the API using Postman.

## 7. Testing
All main API endpoints were tested using Postman.

## 8. Conclusion
The Finance and Expense Management API provides a simple way to manage income and expenses. It uses Flask for backend development and SQLite for database management.
## Additional API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /categories | View categories |
| POST | /categories | Add category |
| GET | /budgets | View budgets |
| POST | /budgets | Add budget |
| GET | /spending-stats | View spending statistics |
