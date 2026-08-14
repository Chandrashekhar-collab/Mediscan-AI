# MediScan AI - Project Structure

## Overview
MediScan AI is a production-grade Medical Imaging Diagnostic System built with Python FastAPI backend, React frontend, and Deep Learning (TensorFlow/Keras).

## Directory Structure

```
mediscan_ai/
├── .gitignore                          # Git ignore rules
├── .env.example                        # Environment variables template
├── README.md                           # Project overview and instructions
├── LICENSE                             # MIT License
├── docker-compose.yml                  # Docker orchestration for services
├── backend/                            # FastAPI Backend Service
│   ├── requirements.txt                # Python dependencies
│   └── app/                            # FastAPI application source
│       ├── main.py                     # FastAPI entry point
│       ├── core/                       # Core configurations and utilities
│       │   ├── config.py               # Application settings
│       │   ├── security.py             # JWT and password hashing
│       │   └── logging.py              # Structured logging setup
│       ├── db/                         # Database layer
│       │   ├── session.py              # SQLAlchemy session management
│       │   └── models.py               # SQLAlchemy ORM models (User, History)
│       ├── api/                        # API routes and endpoints
│       │   ├── auth.py                 # Authentication routes (/signup, /login)
│       │   ├── predict.py              # AI prediction endpoint
│       │   ├── history.py              # History & analytics endpoints
│       │   └── deps.py                 # Shared dependencies (JWT verification)
│       └── schemas/                    # Pydantic data models
│           ├── user.py                 # User request/response models
│           └── history.py              # History & prediction models
├── frontend/                           # React Frontend Application
│   ├── package.json                    # Node.js dependencies
│   ├── vite.config.js                  # Vite build configuration
│   ├── tailwind.config.js              # Tailwind CSS configuration
│   ├── postcss.config.js               # PostCSS configuration
│   ├── .env.example                    # Frontend environment variables
│   ├── .gitignore                      # Frontend Git ignore rules
│   ├── README.md                       # Frontend specific documentation
│   └── src/                            # React application source
│       ├── App.jsx                     # Main application component & routing
│       ├── main.jsx                    # React entry point
│       ├── components/                 # Reusable UI components
│       │   ├── Header.jsx              # Navigation header
│       │   ├── ProtectedRoute.jsx      # Authentication guard
│       │   ├── Toast.jsx               # Notification component
│       │   ├── StatCard.jsx            # Statistics display card
│       │   ├── ImageUpload.jsx         # Image upload with drag-and-drop
│       │   ├── SimpleChart.jsx         # Custom analytics charts
│       │   └── ThemeToggle.jsx         # Dark mode toggle
│       ├── pages/                      # Page-level components
│       │   ├── Login.jsx               # Login page
│       │   ├── Signup.jsx              # Signup page
│       │   ├── Dashboard.jsx           # Main dashboard
│       │   └── History.jsx             # Prediction history page
│       ├── context/                    # Global state contexts
│       │   ├── AuthContext.jsx         # Authentication context
│       │   └── ThemeContext.jsx        # Theme context
│       ├── hooks/                      # Custom React hooks
│       │   ├── useAuth.js              # Auth hook
│       │   └── useTheme.js             # Theme hook
│       ├── utils/                      # Utility functions
│       │   ├── api.js                  # Axios instance for API calls
│       │   └── pdfExport.js            # PDF and CSV export utilities
│       └── styles/                     # Global styles
│           └── index.css               # Tailwind CSS imports
├── ml_service/                         # Machine Learning Service
│   ├── requirements.txt                # Python dependencies
│   ├── model.py                        # Deep Learning model architecture
│   ├── train.py                        # Model training script
│   ├── inference.py                    # Model inference engine
│   └── models/                         # Trained models directory
│       └── pneumonia_detection_model.h5 # Pre-trained model (example)
└── docker/                             # Docker related files
    ├── backend.Dockerfile              # Dockerfile for FastAPI backend
    ├── frontend.Dockerfile             # Dockerfile for React frontend
    └── nginx.conf                      # Nginx configuration for frontend proxy
```

## Modules Completed (1-8)

### Module 1: Project Initialization
- Professional folder structure
- `.gitignore` for version control
- `.env.example` for configuration
- `requirements.txt` for both backend and ML service

### Module 2: ML Service
- **model.py**: CNN architecture with 4 convolutional blocks
- **train.py**: Training script with data augmentation and callbacks
- **inference.py**: Production-ready inference engine with image preprocessing

### Module 3: Backend Module 1
- FastAPI application setup with CORS
- SQLAlchemy ORM with User and History models
- JWT-based authentication
- `/signup` and `/login` endpoints
- Secure password hashing with bcrypt

### Module 4: Backend Module 2
- Structured logging system
- `/predict` endpoint for AI inference
- `/history` endpoint for user scan history
- `/stats` endpoint for dashboard analytics
- Secure file upload handling with UUID

### Module 5: Frontend Module 1
- React app setup with Vite
- React Router for navigation
- Login/Signup pages with form validation
- Authentication context for global state

### Module 6: Frontend Module 2
- Dashboard with statistics cards
- Image upload component with drag-and-drop
- AI prediction display with confidence score
- Custom charts for analytics (pie and bar)
- Header component with user info and logout

### Module 7: Frontend Module 3
- History page with filtering, sorting, and pagination
- PDF report generation (canvas-based)
- CSV export functionality
- Dark mode toggle with theme persistence
- Enhanced mobile responsiveness

### Module 8: Docker, README, License & Final GitHub-Ready Packaging
- `backend.Dockerfile`: Dockerfile for the FastAPI backend
- `frontend.Dockerfile`: Dockerfile for the React frontend
- `nginx.conf`: Nginx configuration for serving frontend and proxying backend
- `docker-compose.yml`: Orchestrates backend and frontend services
- `LICENSE`: MIT License file
- `README.md`: Comprehensive top-level project documentation

## API Endpoints (Completed)

### Authentication
- `POST /api/v1/auth/signup` - User registration
- `POST /api/v1/auth/login` - User login (returns JWT token)

### Prediction
- `POST /api/v1/predict` - Upload X-ray and get AI prediction (requires auth)

### History & Analytics
- `GET /api/v1/history` - Retrieve user's scan history (requires auth)
- `GET /api/v1/history/stats` - Get dashboard statistics (requires auth)

## Database Schema

### Users Table
| Column          | Type      | Description                               |
| :-------------- | :-------- | :---------------------------------------- |
| `id`            | INTEGER   | Primary Key, Auto-increment               |
| `full_name`     | VARCHAR   | User's full name                          |
| `email`         | VARCHAR   | Unique email address, used for login      |
| `hashed_password` | VARCHAR   | Hashed password                           |
| `created_at`    | DATETIME  | Timestamp of user creation                |

### History Table
| Column           | Type      | Description                               |
| :--------------- | :-------- | :---------------------------------------- |
| `id`             | INTEGER   | Primary Key, Auto-increment               |
| `filename`       | VARCHAR   | Original filename of the uploaded image   |
| `file_path`      | VARCHAR   | Path to the stored image file             |
| `prediction`     | VARCHAR   | AI prediction (e.g., "Pneumonia", "Normal") |
| `confidence_score` | FLOAT     | Confidence score of the prediction        |
| `created_at`     | DATETIME  | Timestamp of the prediction               |
| `owner_id`       | INTEGER   | Foreign Key referencing `users.id`        |

## Technology Stack

### Backend
- FastAPI 0.111.0
- SQLAlchemy 2.0.30
- Pydantic 2.7.4
- python-jose (JWT)
- bcrypt (Password hashing)

### ML Service
- TensorFlow 2.16.1
- Keras 3.3.3
- OpenCV 4.10.0.84
- scikit-learn 1.5.0
- NumPy 1.26.4

### Frontend
- React 18
- Vite
- Tailwind CSS
- React Router
- Axios
- Lucide React

### Deployment & Tools
- Docker
- Docker Compose
- Nginx
- Git

## Running the Project with Docker Compose

```bash
# From the project root directory (mediscan_ai/)
docker compose up --build -d
```

- The frontend will be available at `http://localhost:3000`.
- The backend API will be available internally within Docker at `http://backend:8000` and proxied by Nginx for the frontend.

To stop the services:

```bash
docker compose down
```

## Local Development

Refer to `backend/README.md` and `frontend/README.md` for detailed local development instructions for each service.

