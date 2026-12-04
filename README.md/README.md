
# SmartStock – Inventory Management System

SmartStock is a web-based Inventory Management System developed using Python Flask and MySQL. It helps businesses manage products, organize categories, monitor stock levels, and generate inventory reports through a simple and user-friendly interface.

## 🚀 Features

- **Dashboard:** Provides an overview of inventory information.
- **Product Management:** Add, view, edit, and manage products.
- **Category Management:** Organize products into different categories.
- **Stock Management:** Monitor available stock quantities.
- **Reports:** View inventory-related reports.
- **Database Integration:** Store and retrieve inventory data using MySQL.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| MySQL | Database management |
| HTML5 | Frontend structure |
| CSS3 | Styling and user interface |
| MySQL Workbench | Database administration |

## 📂 Project Structure

```text
SmartStock/
│
├── static/
│   └── css/
│       └── style.css
│
├── templates/
│   ├── base.html
│   ├── categories.html
│   ├── dashboard.html
│   ├── edit_product.html
│   ├── products.html
│   ├── reports.html
│   └── stock.html
│
├── .gitignore
├── app.py
├── db.py
├── test_db.py
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Jobin101/SmartStock-Inventory-Management-System.git
```

### 2. Navigate to the Project Directory

```bash
cd SmartStock-Inventory-Management-System
```

### 3. Create a Virtual Environment

```bash
python3 -m venv .venv
```

### 4. Activate the Virtual Environment

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install flask pymysql python-dotenv
```

### 6. Configure MySQL Database

- Start your MySQL Server.
- Open MySQL Workbench.
- Create the required database.
- Configure your database connection details in the project.
- Ensure the database credentials match your Flask application configuration.

### 7. Run the Application

```bash
python app.py
```

### 8. Open in Browser

```text
http://127.0.0.1:5000
```

## 🎯 Project Objective

The main objective of SmartStock is to simplify inventory management by reducing manual work, improving stock tracking, organizing product information, and providing better visibility into inventory operations.

## 👨‍💻 Developer

**Jobin G J**

GitHub: [Jobin101](https://github.com/Jobin101)

---

⭐ If you find this project useful, consider giving it a star!