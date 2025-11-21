# Pharmacy Management System

A comprehensive Pharmacy Management System designed to streamline medicine inventory, billing, sales, and customer management. This project helps pharmacists efficiently track stock levels, process sales, manage suppliers, and generate essential reports.

---

## 🚀 Features

### **1. Inventory Management**

* Add, update, and delete medicines
* Track stock levels and expiry dates
* Categorize medicines (tablets, syrups, injections, etc.)
* Automatic low-stock alerts

### **2. Sales & Billing**

* Generate detailed invoices
* Auto-calculate totals, discounts, and taxes
* Track daily/monthly sales

### **3. Supplier Management**

* Add and manage supplier details
* Track purchase orders

### **4. Customer Management**

* Maintain customer records
* Track purchase history

### **5. Reports Module**

* Inventory reports
* Sales reports
* Expiry reports
* Profit/Loss summary

### **6. User Authentication**

* Secure login system
* Admin and staff roles

---

## 🛠️ Technologies Used

* **Frontend:** HTML, CSS, JavaScript / React (if applicable)
* **Backend:** PHP / Node.js / Laravel (based on your version)
* **Database:** MySQL
* **Tools:** phpMyAdmin, XAMPP/WAMP

---

## 📦 Installation Guide

### **1. Clone the Repository**

```bash
 git clone https://github.com/your-username/pharmacy-management-system.git
```

### **2. Import Database**

* Open **phpMyAdmin**
* Create a database (e.g., `pharmacy_db`)
* Import the `.sql` file provided in the project

### **3. Configure Backend**

Update database settings in your configuration file:

```php
$servername = "localhost";
$username = "root";
$password = "";
$dbname = "pharmacy_db";
```

### **4. Start Server**

* Run Apache & MySQL from XAMPP
* Open in browser:

```
http://localhost/pharmacy-management-system/
```

---

## 📋 Usage Instructions

* Login using admin credentials
* Add medicines and suppliers before processing sales
* Navigate dashboard for quick insights
* Generate reports from the "Reports" section

---

## 📁 Project Structure

```
├── config/
├── public/
├── src/
│   ├── controllers/
│   ├── models/
│   ├── views/
├── database/
└── README.md
```

---

## 🧪 Testing

* Ensure all modules run smoothly on both local and production servers
* Validate expiry alerts and billing calculations

---

## 🧑‍💻 Developer

**Your Name:** Aniket Pratap Singh
**Role:** Full-Stack Developer

---

## 📜 License

This project is open-source and free to use under the MIT License.

---

## 🙌 Acknowledgements

* Open-source libraries and tools
* Community support

---

If you'd like, I can also generate a **professional GitHub-ready README with badges**, screenshots, and installation GIFs!
