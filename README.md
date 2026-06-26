# Institutional Consumption Pattern Analyzer

[![React](https://img.shields.io/badge/Frontend-React-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![Flask](https://img.shields.io/badge/Backend-Flask-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![Build Status](https://img.shields.io/badge/Status-Stable-success?style=for-the-badge)](#)

> **Ganga Maxx Marketplace Internship Program**
> *Transforming Institutional Purchase Data into Actionable Business Intelligence.*

The **Institutional Consumption Pattern Analyzer** is a robust, full-stack B2B analytics platform. It is designed to help suppliers analyze purchasing behavior, track consumption trends, identify customer churn risk, and predict future reorder opportunities for cleaning and hygiene products across various institutions (hospitals, schools, colleges, hotels, corporate offices, and facility managers).

---

## 🚀 Key Features

* **📦 Institutional Order Management:** Comprehensive tracking of customer accounts, hygiene product SKU catalogs, and order history.
* **📊 Consumption Analytics:** Monthly consumption charts, seasonal demand spikes, and purchase pattern trend line plotting.
* **🔮 Reorder Prediction Engine:** Algorithmic calculation of estimated reorder dates based on historical product usage frequency.
* **⚠️ Risk & Opportunity Alerts:** Churn alerts when institutional ordering falls below baseline consumption rates.
* **🖥️ Interactive Dashboard:** Sleek, modern dashboard visualization with responsive metrics, charts, and table export capabilities (PDF/CSV).
* **💡 AI-Powered Business Insights:** (Optional) Automated consumption summaries and action plans leveraging LLM (Google Gemini / OpenAI) API integrations.

---

## 🛠️ Technology Stack

| Layer | Technology | Description |
| :--- | :--- | :--- |
| **Frontend** | React, HTML5, CSS3, Vite | Modern UI, responsive flexbox layout, interactive charts |
| **Backend** | Python Flask, Flask-SQLAlchemy | REST API endpoints, prediction logic, data processing |
| **Database** | PostgreSQL / SQLite | SQLite locally for development, Neon/Render PostgreSQL in production |
| **AI Insights**| Google Gemini API | Automated AI recommendation generator |
| **Testing** | Postman, Flask Test Client | End-to-end API route validation |

---

## 📐 System Architecture

The following block diagram represents the data flow of the application:

```mermaid
graph TD
    A[React Client] <-->|JSON REST APIs| B[Flask Server]
    B <-->|SQL Queries / ORM| C[(PostgreSQL / SQLite Database)]
    B -->|Rule-Based Engine| D[Reorder Predictor]
    B -->|External API Calls| E[Gemini API Insights]
    D -.->|Calculated Output| B
    E -.->|AI Recommendations| B
```

---

## 📂 Project Structure

```text
Institutional-Consumption-Pattern-Analyzer/
├── api/                   # Vercel Serverless Function entrypoint
│   └── app.py
├── backend/               # Flask Application backend
│   ├── __pycache__/       # Python cache (ignored by git)
│   ├── analyzer.py        # Trend analysis & reorder prediction engine
│   ├── app.py             # Main Flask server entrypoint
│   ├── config.py          # App configurations & environment loading
│   ├── database.db        # Local database file (ignored by git)
│   ├── database.py        # DB instance definition
│   ├── models.py          # Database models (SQLAlchemy)
│   ├── requirements.txt   # Python backend requirements
│   ├── seed.py            # Predefined mock data seeding logic
│   ├── test_app.py        # Backend API test suite
│   ├── test_err.py        # Error handling tests
│   └── trigger_seed.py    # Command-line utility to trigger seeding
├── frontend/              # Vite + React frontend
│   ├── dist/              # Built frontend bundle (ignored by git)
│   ├── node_modules/      # Frontend dependencies (ignored by git)
│   ├── src/               # React components, stylesheet, and views
│   │   ├── components/    # Reusable UI widgets & layout wrapper
│   │   ├── App.jsx        # Core application router and controller
│   │   ├── index.css      # Design system CSS rules
│   │   └── main.jsx       # React entry point
│   ├── index.html         # Main SPA entry html
│   ├── package.json       # Frontend scripts and requirements
│   └── vite.config.js     # Vite builder setup
├── DATABASE_SCHEMA.sql    # Raw PostgreSQL DDL Schema file
├── README.md              # Project documentation
└── vercel.json            # Vercel deployment configurations
```

---

## ⚙️ Installation & Setup

### Prerequisites
Make sure you have the following installed on your system:
- **Node.js** (v18 or higher)
- **Python** (v3.10 or higher)
- **PostgreSQL** (Optional, required for PostgreSQL production environments)
- **Git**

---

### 1. Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - **Windows:**
     ```bash
     venv\Scripts\activate
     ```
   - **macOS / Linux:**
     ```bash
     source venv/bin/activate
     ```

4. Install the backend dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Setup Environment Variables (Optional):
   Create a `.env` file in the `backend/` directory:
   ```env
   # Set to target production database URL, otherwise defaults to local SQLite database
   DATABASE_URL=postgresql://user:password@localhost:5432/institutional_analyzer
   # Optional: Google Gemini API Key for AI Insights
   GEMINI_API_KEY=your_gemini_api_key_here
   # Optional: Flask Secret Key
   SECRET_KEY=your_custom_secret_key_here
   ```

6. Seed the database with mock records (optional but recommended for previewing):
   ```bash
   python trigger_seed.py
   ```

7. Run the backend development server:
   ```bash
   python app.py
   ```
   The Flask API will run locally at: `http://localhost:5000`

---

### 2. Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd ../frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Launch the development server:
   ```bash
   npm run dev
   ```
   The Vite React application will start at: `http://localhost:5173`

---

### 3. Database Setup (Standalone PostgreSQL Option)

If you prefer to configure a standalone local PostgreSQL instance instead of the default SQLite local database:

1. Create a database in your PostgreSQL instance:
   ```sql
   CREATE DATABASE institutional_analyzer;
   ```

2. Run the provided schema file to construct the tables:
   ```bash
   psql -U postgres -d institutional_analyzer -f DATABASE_SCHEMA.sql
   ```

---

## 📡 API Reference

Here are the primary API routes provided by the backend:

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/dashboard` | `GET` | Retrieves analytics metrics, low stock items, reorder alerts, and summary stats. |
| `/api/orders` | `GET` / `POST` | Fetches all purchase orders / creates a new purchase order. |
| `/api/records/<id>` | `GET` | Fetches details and prediction records for a specific institutional customer. |
| `/api/process-consumption` | `POST` | Manually triggers the reorder calculation and pattern analyzer engine. |

For detailed API payload schemas, query parameters, and responses, please check [API_SPECIFICATION.md](file:///d:/Institutional%20Consumption%20Pattern%20Analyzer/API_SPECIFICATION.md).

---

## 📖 Internship Review Milestones

* **Review 1:** Problem definition, visual wireframes ([WIREFRAMES.md](file:///d:/Institutional%20Consumption%20Pattern%20Analyzer/WIREFRAMES.md)), project planning ([IMPLEMENTATION_PLAN.md](file:///d:/Institutional%20Consumption%20Pattern%20Analyzer/IMPLEMENTATION_PLAN.md)).
* **Review 2:** Core API architecture ([ARCHITECTURE.md](file:///d:/Institutional%20Consumption%20Pattern%20Analyzer/ARCHITECTURE.md)), Database schema design ([DATABASE_SCHEMA.sql](file:///d:/Institutional%20Consumption%20Pattern%20Analyzer/DATABASE_SCHEMA.sql)), and initial backend/frontend setup.
* **Review 3:** Finished full-stack prototype, analytical reorder predictions, AI insights, and Vercel/Render production deployment.

For contribution guidelines and version control instructions, review [CONTRIBUTING.md](file:///d:/Institutional%20Consumption%20Pattern%20Analyzer/CONTRIBUTING.md).

---

## 📄 License
This project is developed as part of the **Ganga Maxx Marketplace Internship Program** for educational and demonstration purposes. All rights reserved.
