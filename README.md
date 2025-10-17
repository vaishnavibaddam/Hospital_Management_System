# 🏥 Hospital Management System

A **Hospital Management System** built using **Python, Streamlit, and MySQL**.  
This system allows you to manage **Doctors, Patients, Appointments, Bills**, and view **Reports & Analytics**. It includes **user authentication with role-based access** (Admin, Doctor, Receptionist).

---

## **Features**

- User **Registration & Login** with hashed passwords (SHA-256).  
- **Role-based access control**:
  - Admin: Full access
  - Receptionist: Manage Patients, Appointments, Bills
  - Doctor: View Appointments & Reports
- Manage **Doctors**:
  - Add, View, Update, Delete
- Manage **Patients**:
  - Add, View, Update, Delete
- Manage **Appointments**:
  - Book, View, Delete
- Manage **Bills**:
  - Add, View, Delete
- View **Reports**:
  - Patients per Doctor
  - Upcoming Appointments
  - Pending Bills
- Password hashing using **SHA-256**
- **Streamlit UI** for an interactive web interface


## **Tech Stack**

- **Frontend / Web Interface:** Streamlit  
- **Backend / Database:** MySQL  
- **Language:** Python 3.x  
- **Libraries:** pandas, mysql-connector-python, hashlib, datetime  

---

## **Installation & Setup**

1. **Clone the repository**

```bash
git clone https://github.com/yourusername/hospital-management-system.git
cd hospital-management-system
