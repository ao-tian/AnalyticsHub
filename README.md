# AnalyticsHub - Healthcare Analytics Platform

A comprehensive full-stack healthcare analytics platform for clinic operations, featuring advanced SQL analytics, data visualization dashboards, and interactive filtering capabilities.

## Technology Stack

### Backend
- **Python 3.11+** - Core programming language
- **FastAPI 0.104.1** - Modern, high-performance web framework for building REST APIs with automatic OpenAPI documentation
- **PostgreSQL 14+** - Advanced relational database with support for complex queries, window functions, and CTEs
- **SQLAlchemy 2.0.23** - Python SQL toolkit and Object-Relational Mapping (ORM) library for database interactions
- **Psycopg2-binary 2.9.9** - PostgreSQL database adapter for Python
- **Pandas 2.1.3** - Data manipulation and analysis library for ETL operations
- **NumPy 1.26.2** - Numerical computing library
- **Alembic 1.12.1** - Database migration tool for SQLAlchemy
- **Pydantic 2.5.0** - Data validation using Python type annotations
- **Python-dotenv 1.0.0** - Environment variable management
- **Faker 20.1.0** - Synthetic data generation library
- **Uvicorn 0.24.0** - ASGI server for running FastAPI applications
- **Pytest 7.4.3** - Testing framework for Python
- **HTTPX 0.25.2** - HTTP client library for testing async endpoints

### Frontend
- **React 18.2.0** - Modern UI library for building interactive user interfaces
- **React Router DOM 6.20.0** - Declarative routing for React applications
- **React Bootstrap 2.10.10** - Bootstrap 5 components built for React
- **Bootstrap 5.3.8** - CSS framework for responsive, mobile-first design
- **Recharts 2.10.3** - Composable charting library built on React and D3
- **Axios 1.6.2** - Promise-based HTTP client for making API requests
- **Zustand 4.4.7** - Lightweight state management library
- **Vite 5.0.8** - Next-generation frontend build tool and development server
- **ESLint 8.55.0** - JavaScript and TypeScript linting utility

### Development Tools
- **Git** - Version control system
- **Node.js 18+** - JavaScript runtime for frontend development
- **PostgreSQL** - Database server
- **Kaggle CLI** - Command-line interface for downloading datasets from Kaggle

## Demo Images

<img src="images/demo1.png" alt="Dashboard View" width="100%" style="margin-bottom: 2rem;">

<img src="images/demo2.png" alt="No-Shows Analytics" width="100%" style="margin-bottom: 2rem;">

<img src="images/demo3.png" alt="Revenue Analytics" width="100%">

## Setup Guide

This guide will walk you through setting up AnalyticsHub from scratch, from cloning the repository to running the full-stack application with all analytics dashboards.

### Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.11+** - [Download Python](https://www.python.org/downloads/)
- **PostgreSQL 14+** - [Download PostgreSQL](https://www.postgresql.org/download/)
- **Node.js 18+** - [Download Node.js](https://nodejs.org/)
- **Git** - [Download Git](https://git-scm.com/downloads)
- **Kaggle Account** (for downloading datasets) - [Sign up here](https://www.kaggle.com/account)

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd AnalyticsHub
```

### Step 2: Set Up Python Backend

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Set Up PostgreSQL Database

1. **Create the database:**
   ```bash
   createdb analytics_hub
   ```

2. **Create environment file:**
   Create a file `backend/.env` with your database connection string:
   ```bash
   # On macOS/Linux (default user)
   DATABASE_URL=postgresql://$(whoami)@localhost:5432/analytics_hub
   
   # Or explicitly (replace 'your_username' with your PostgreSQL username)
   DATABASE_URL=postgresql://your_username@localhost:5432/analytics_hub
   
   # With password (if required):
   # DATABASE_URL=postgresql://username:password@localhost:5432/analytics_hub
   ```

   **Note:** The database user typically matches your system username on macOS/Linux. If you encounter connection errors, check your PostgreSQL setup.

### Step 4: Download Required Datasets

**Important:** Large dataset files are not included in the Git repository (they're excluded via `.gitignore`). You need to download them before running the application.

#### Install Kaggle CLI

```bash
pip install kaggle
```

#### Set Up Kaggle Credentials

1. Go to https://www.kaggle.com/account
2. Click "Create New API Token" to download `kaggle.json`
3. Place it in `~/.kaggle/kaggle.json` (create the directory if needed)
4. Set permissions: `chmod 600 ~/.kaggle/kaggle.json`

#### Download Datasets

Navigate to the project root and create the necessary directories:

```bash
cd /path/to/AnalyticsHub
mkdir -p data/raw/appointments
mkdir -p data/raw/reference
mkdir -p data/raw/reference/hcpc2026_jan
```

**Dataset 1: Medical Appointment No Shows (REQUIRED)**

- **Kaggle Link:** https://www.kaggle.com/datasets/joniarroba/noshowappointments
- **Dataset ID:** `joniarroba/noshowappointments`
- **Download Command:**
  ```bash
  kaggle datasets download -d joniarroba/noshowappointments -p data/raw/appointments/
  cd data/raw/appointments/
  unzip noshowappointments.zip
  # Ensure the file is named: KaggleV2-May-2016.csv
  cd ../../..
  ```
- **Required File:** `data/raw/appointments/KaggleV2-May-2016.csv`
- **Size:** ~110,528 rows
- **Description:** Contains patient appointment data including scheduled dates, appointment dates, demographics, medical conditions, SMS notifications, and no-show status.

**Dataset 2: ICD-10 Diagnosis Codes (Optional but Recommended)**

- **Kaggle Link:** https://www.kaggle.com/datasets/mrhell/icd10cm-codeset-2023
- **Dataset ID:** `mrhell/icd10cm-codeset-2023`
- **Download Command:**
  ```bash
  kaggle datasets download -d mrhell/icd10cm-codeset-2023 -p data/raw/reference/
  cd data/raw/reference/
  unzip icd10cm-codeset-2023.zip
  # Place ICDCodeSet.csv in data/raw/reference/
  cd ../../..
  ```
- **Required File:** `data/raw/reference/ICDCodeSet.csv`
- **Size:** ~73,640 codes
- **Description:** Complete ICD-10-CM diagnosis codes for 2023, used for assigning diagnoses to patient visits in the clinical analytics module.

**Dataset 3: HCPCS/CPT Procedure Codes (Optional - CMS Source)**

- **Source:** Centers for Medicare & Medicaid Services (CMS)
- **Link:** https://www.cms.gov/medicare/coding-billing/healthcare-common-procedure-system/quarterly-update
- **Download Instructions:**
  1. Visit the CMS link above
  2. Download the latest "Alpha-Numeric HCPCS File (ZIP)" (January 2026 or most recent)
  3. Extract ZIP file to `data/raw/reference/hcpc2026_jan/`
- **Description:** Complete HCPCS Level II codes including CPT codes, used for billing and revenue analysis.

### Step 5: Generate Synthetic Data

The application uses Python scripts to generate complementary synthetic data for staff, patients, diagnoses, and billing records.

```bash
# From project root, with virtual environment activated
cd backend

# Run the data generation script
python -m backend.scripts.data_generation.generate_all

# Or if you're already in the backend directory:
python -m scripts.data_generation.generate_all
```

This will generate the following files:
- `data/raw/staff/staff.csv` - Staff and doctor master data
- `data/raw/patients/patients.csv` - Patient master data with demographics
- `data/raw/patients/diagnoses.csv` - Diagnosis assignments to patient visits
- `data/raw/billing/billing.csv` - Billing records with CPT codes, amounts, and payment status

### Step 6: Run ETL Pipeline

Load all data into the PostgreSQL database:

```bash
# From project root, with virtual environment activated
cd backend

# Run the ETL pipeline
python -m backend.src.etl.load_data

# Or if you're already in the backend directory:
python -m src.etl.load_data
```

The ETL pipeline will:
1. Create all database tables
2. Load staff data
3. Load patient data
4. Load appointment data (from Kaggle dataset)
5. Load diagnosis data
6. Load billing data

### Step 7: Set Up Frontend

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Create environment file (optional, defaults to localhost:8000)
# Create frontend/.env.local with:
# VITE_API_URL=http://localhost:8000
```

### Step 8: Run the Application

**Terminal 1 - Start Backend API:**

```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python run_api.py
```

The API will start on `http://localhost:8000`

**Terminal 2 - Start Frontend Development Server:**

```bash
cd frontend
npm run dev
```

The frontend will start on `http://localhost:5173`

### Step 9: Access the Application

Open your browser and navigate to:
- **Frontend:** http://localhost:5173
- **API Documentation:** http://localhost:8000/docs (FastAPI automatic Swagger UI)

### Verification

To verify everything is working correctly:

1. **Check Database Connection:**
   ```bash
   cd backend
   python -c "from src.database import SessionLocal; db = SessionLocal(); print('✅ Database connection successful'); db.close()"
   ```

2. **Check API Health:**
   ```bash
   curl http://localhost:8000/health
   ```

3. **Verify Data Loaded:**
   ```bash
   cd backend
   python -c "from src.database import SessionLocal; from src.database.models import Appointment; db = SessionLocal(); count = db.query(Appointment).count(); print(f'✅ Loaded {count} appointments'); db.close()"
   ```

### Project Structure

```
AnalyticsHub/
├── backend/
│   ├── src/
│   │   ├── api/              # FastAPI route handlers
│   │   ├── database/         # SQLAlchemy models and queries
│   │   ├── etl/              # ETL pipeline for loading data
│   │   └── main.py           # FastAPI application entry point
│   ├── scripts/
│   │   └── data_generation/  # Scripts to generate synthetic data
│   ├── requirements.txt      # Python dependencies
│   └── run_api.py           # Script to run the API server
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API service layer
│   │   └── App.jsx          # Main React application
│   ├── package.json         # Node.js dependencies
│   └── vite.config.js       # Vite configuration
├── data/
│   └── raw/                 # Raw datasets (downloaded from Kaggle)
└── images/                  # Demo screenshots
```

### Features

- **Dashboard Overview:** High-level metrics and KPIs for clinic operations
- **No-Show Analytics:** Track appointment no-show rates by day, hour, and demographics with filtering
- **Revenue Analytics:** Revenue trends, service type analysis, and payment status tracking
- **Patient Analytics:** Patient retention, lifetime value, and cohort analysis
- **Doctor Performance:** Staff productivity metrics, patient load, and performance rankings
- **Clinical Analytics:** Diagnosis trends, condition prevalence, and treatment patterns
- **Interactive Filtering:** Advanced filtering capabilities on Dashboard and No-Shows pages with sidebar interface

### Troubleshooting

**Database Connection Issues:**
- Ensure PostgreSQL is running: `pg_isready`
- Verify database exists: `psql -l | grep analytics_hub`
- Check `.env` file has correct `DATABASE_URL`

**Dataset Not Found Errors:**
- Verify Kaggle datasets are downloaded and in correct locations
- Check file names match exactly (case-sensitive)
- Ensure CSV files are unzipped

**Port Already in Use:**
- Backend default: Change port in `run_api.py` or use `--port` flag with uvicorn
- Frontend default: Vite will prompt to use next available port

**Module Import Errors:**
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`
- Check Python path includes project root

