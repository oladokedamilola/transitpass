# 🚍 TransitPass – A Digital Transport Pass & Safety Alert System

TransitPass is a Django-powered web application that modernizes urban public transportation by introducing digital transport passes, secure driver verification, and real-time danger zone reporting. Designed for commuters and drivers in metropolitan areas, TransitPass promotes accountability, safety, and cashless commuting.

---

## 🔗 Project Demo

👉 *Coming Soon* — To preview locally, see setup instructions below.

---

## 📌 Features

### ✅ Passenger
- Register and verify identity (NIN/BVN-based simulation)
- View available transport routes
- Purchase digital transport passes using simulated wallet
- Generate unique pass ID with QR code and expiry time
- Report agbero (street tout) disruptions by location and reason
- Get notified of approved danger zones
- View and manage profile

### ✅ Driver
- Register and verify identity + driving license (simulated)
- Access dashboard only after license validation
- Validate passenger passes using pass ID or QR scan
- View assigned transport routes
- Report agbero activity
- Receive notifications about assigned routes and approved reports
- Update personal profile

### ✅ Admin
- Access custom dashboard and Django admin
- View all users and their verification statuses
- Approve/reject agbero reports
- Manage transport routes and assign drivers
- Monitor system activity and validate license data

---

## ⚙️ Technology Stack

- **Backend**: Python, Django
- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
- **Database**: SQLite (development); supports MySQL
- **QR Code Generation**: `django-qr-code`
- **Map & Geolocation**: Leaflet.js
- **Authentication**: Role-based (Passenger, Driver, Admin)

---

## 📂 Project Structure

```bash
transitpass/
├── accounts/               # User auth, identity verification
├── transport/              # Passes, routes, reports
├── templates/              # Frontend HTML templates
├── static/                 # CSS, images, JS
├── core/                   # Homepage and general views
├── db.sqlite3              # Development database
└── manage.py
````

---

## 🛠️ Getting Started (Local Setup)

### 1. Clone the Repository

```bash
git clone https://github.com/oladokedamilola/transitpass.git
cd transitpass
```

### 2. Create and Activate Virtual Environment

```bash
python -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply Migrations

```bash
python manage.py migrate
```

### 5. Create a Superuser

```bash
python manage.py createsuperuser
```

### 6. Run the Development Server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` in your browser.

---

## 🧪 Simulated Databases

This project uses two simulated databases for verification:

* **Identity Database (NIN/BVN)**
* **License Database** (includes license number, address, phone, and status)

These are preloaded and queried during the user verification steps.

---

## 📌 Key Pages

| Page                   | Description                        |
| ---------------------- | ---------------------------------- |
| `/`                    | Homepage                           |
| `/login/`              | Login for all user types           |
| `/register/passenger/` | Passenger registration             |
| `/register/driver/`    | Driver registration                |
| `/verify/identity/`    | NIN/BVN verification (first login) |
| `/verify/license/`     | License check for drivers          |
| `/dashboard/`          | Role-based user dashboard          |
| `/purchase-pass/`      | Pass buying page for passengers    |
| `/my-passes/`          | Passenger’s pass history           |
| `/report-agbero/`      | Report form for agbero incidents   |
| `/routes/`             | View routes (passenger)            |
| `/assigned-routes/`    | View assigned routes (driver)      |
| `/admin/`              | Django Admin panel                 |

---

## 🔐 Security Features

* Role-based access control
* Identity & license verification before dashboard access
* Simulated wallet prevents unauthorized purchases
* Admin-controlled danger zone verification to avoid false alarms
* QR code expiry and unique validation logic

---

## ⚠️ Known Limitations

* Payment system is simulated using wallet balances; real integration can use Paystack or Flutterwave.
* Google Maps API was replaced by Leaflet.js due to billing restrictions.

---

## 📈 Future Enhancements

* Integrate real payment APIs
* Add driver/passenger feedback and rating system
* Enable SMS notifications for route updates
* Deploy to cloud (e.g., Heroku, PythonAnywhere)

---

## 👨‍💻 Author

**Oladoke Damilola**
GitHub: [@oladokedamilola](https://github.com/oladokedamilola)

---

## 📄 License

This project is for educational and academic use.
Feel free to fork and build upon it with credit to the author.

```
