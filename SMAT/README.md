# SMAT – Smart Medical Assistant

SMAT is a Flask-based web application that acts as a smart medical assistant.  
It combines user authentication, an admin dashboard, and a machine-learning model to help with medical-related predictions and information.

---

## Features

- **User authentication**
  - Registration, login, logout
  - Session management via `Flask-Login`
  - Password hashing with `Flask-Bcrypt`

- **Admin module**
  - Separate `/admin` section
  - Admin credentials configurable via environment variables

- **Main application**
  - Public and authenticated views under the main blueprint
  - Integration with a trained ML model for predictions

- **Database**
  - MySQL backend (`mysql-connector-python`)
  - Centralized DB helper functions for queries and transactions
  - Initialization scripts for schema and seed data (e.g. hospitals)

- **Machine Learning**
  - Training scripts in `ml_model` / `app/ml`
  - Model artifacts loaded from `ml_data` (model, encoder, features)

---

## Tech Stack

- **Backend**: Python, Flask
- **Auth**: Flask-Login, Flask-Bcrypt, Flask-WTF
- **Database**: MySQL (`mysql-connector-python`)
- **ML & Data**: scikit-learn, pandas, numpy, joblib
- **Config**: python-dotenv

---

## Project Structure

Key parts of the repository:

- `run.py` – Application entry point (`python run.py`)
- `app/`
  - `__init__.py` – `create_app` factory, blueprint registration, login manager setup
  - `config.py` – Configuration and environment variables
  - `db.py` – Database connection and query helpers
  - `models/`
    - `user.py` – User model and related DB logic
  - `auth/` – Authentication blueprint (login, register, logout)
  - `main/` – Main site views
  - `admin/` – Admin routes and views
  - `ml/` – ML integration (training/prediction, loading model files)
- `ml_model/`
  - `train.py` – Offline training script for the ML model
- `init_db.py` – Database schema / initial setup script
- `add_chennai_hospitals.py` – Example data seeding for hospitals
- `requirements.txt` – Python dependencies

(Your actual tree may contain additional folders like `templates/` and `static/` for HTML, CSS, and JS.)

---

## Prerequisites

- **Python** 3.x installed (`python` / `python3` in your PATH)
- **MySQL** server running locally or accessible remotely
- A MySQL user with permission to create and access the SMAT database

---

## Installation

1. **Clone / download the project** and open a terminal in the project root:

   ```bash
   cd SMAT
   ```

2. **Create and activate a virtual environment (recommended):**

   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .\.venv\Scripts\activate
   # Linux/macOS
   # source .venv/bin/activate
   ```

3. **Install Python dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

---

## Configuration

SMAT reads configuration via environment variables (through `python-dotenv`) with sensible defaults.

You can create a `.env` file in the project root:

```env
# Flask
SECRET_KEY=change-this-in-production
DEBUG=True

# MySQL
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DB=smat_db

# Admin user
ADMIN_EMAIL=admin@smat.com
ADMIN_PASSWORD=Admin@123
```

If variables are not set, the defaults from `app/config.py` are used.

---

## Database Setup

1. **Create the database** (example using MySQL):

   ```sql
   CREATE DATABASE smat_db
     CHARACTER SET utf8mb4
     COLLATE utf8mb4_unicode_ci;
   ```

2. **Run DB initialization script(s)** from the project root:

   ```bash
   python init_db.py
   ```

3. **(Optional) Seed sample data**, e.g. hospitals:

   ```bash
   python add_chennai_hospitals.py
   ```

---

## Running the Application

From the project root:

```bash
python run.py
```

By default, this starts the Flask development server on:

- `http://0.0.0.0:5000` (reachable as `http://localhost:5000` in your browser)

---

## Machine Learning

- Training scripts are located under:
  - `ml_model/train.py`
  - `app/ml/train_model.py`
- Model files are expected under `ml_data/` as configured in `app/config.py`:
  - `model.pkl`
  - `label_encoder.pkl`
  - `features.pkl`

To retrain or update the model, run the appropriate training script, which will regenerate these artifacts used by the predictor (`app/ml/predictor.py`).

---

## Development Notes

- **Debug mode** is controlled by the `DEBUG` environment variable and config classes in `app/config.py`.
- **Login redirection**:
  - Unauthenticated access to protected routes is redirected to the `auth.login` view.
- **Error handling & logging**:
  - DB helpers in `app/db.py` handle transactions and print errors when queries fail.

---

## License

Add your project’s license information here (e.g. MIT, Apache 2.0, proprietary, etc.).

