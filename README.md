# 🍅 Tomato Live – Smart Delivery & Order Tracking Platform

Tomato Live is a Python-based delivery management platform built using **FastAPI**. It provides backend functionality for user authentication, order management, rider management, delivery dispatch, live order tracking, and payment processing.

The project focuses on building a structured and scalable REST API for managing the complete delivery workflow.

## 🚀 Features

- **User Authentication:** User registration and login with JWT-based authentication.
- **Order Management:** Create and manage customer orders.
- **Rider Management:** Manage rider information and delivery availability.
- **Smart Dispatch:** Handle delivery assignment and dispatch operations.
- **Live Order Tracking:** Track order and delivery status.
- **Payment Management:** Manage payment-related operations.
- **API Documentation:** Interactive API documentation using Swagger UI.
- **Database Integration:** SQLite database for data persistence.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| SQLite | Database |
| JWT | Authentication |
| Pydantic | Data validation |
| Uvicorn | ASGI server |
| Pytest | Testing |

## 📁 Project Structure

```text
Tomato-Live/
│
├── app/
│   ├── schemas/
│   │   └── user.py
│   │
│   └── services/
│       ├── __init__.py
│       ├── auth_service.py
│       ├── dispatch_service.py
│       ├── order_service.py
│       ├── payment_service.py
│       └── rider_service.py
│
├── tests/
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/kidilesneha-wq/Tomato-Live.git
```

### 2. Navigate to the project directory

```bash
cd Tomato-Live
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python -m uvicorn main:app --reload
```

The application will run at:

`http://127.0.0.1:8000`

## 📚 API Documentation

After starting the application, access the interactive API documentation:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## 🔑 API Modules

| Module | Description |
|---|---|
| Authentication | User registration and login |
| Orders | Customer order management |
| Riders | Rider management |
| Dispatch | Delivery assignment |
| Tracking | Order tracking |
| Payments | Payment operations |

## 🎯 Project Objective

The main objective of Tomato Live is to develop a backend platform that simplifies delivery operations by integrating customer orders, rider management, dispatch operations, tracking, and payment functionality into one application.

## 🔮 Future Enhancements

- Real-time tracking using WebSockets.
- Map integration for delivery locations.
- Payment gateway integration.
- Automated rider assignment optimization.
- Admin dashboard.
- Cloud deployment.

## 👩‍💻 Developer

**Sneha Kidile**

GitHub: [@kidilesneha-wq](https://github.com/kidilesneha-wq)

Project Repository: [Tomato-Live](https://github.com/kidilesneha-wq/Tomato-Live)

---

⭐ If you find this project interesting, feel free to explore the repository!