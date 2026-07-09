# SkillWave Backend

A Flask-based REST API for the SkillWave job intelligence platform.

## 🚀 Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Run development server
python run.py

# Or use Flask CLI
export FLASK_APP=run.py
export FLASK_ENV=development
flask run
```

## 📁 Structure

- **app/models/** - Database models (User, Job, Analytics)
- **app/routes/** - API endpoints (auth, jobs, analytics, users)
- **app/services/** - Business logic services
- **config.py** - Configuration management

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/refresh` - Refresh JWT token
- `POST /api/auth/logout` - Logout

### Jobs
- `GET /api/jobs?page=1&limit=20` - Get all jobs
- `GET /api/jobs/:id` - Get job details
- `POST /api/jobs/search` - Search jobs with filters
- `POST /api/jobs/:id/apply` - Apply to job (requires auth)

### Analytics
- `GET /api/analytics/skills` - Get skill demand analytics
- `POST /api/analytics/skill-gap` - Get skill gap for target role
- `GET /api/analytics/trending` - Get trending skills
- `GET /api/analytics/platforms` - Get platform distribution

### User
- `GET /api/user/profile` - Get user profile (requires auth)
- `PUT /api/user/profile` - Update profile (requires auth)
- `POST /api/user/skills` - Add skills (requires auth)
- `DELETE /api/user/skills/:skill` - Remove skill (requires auth)

## 📊 Database

Uses SQLAlchemy ORM with SQLite (development) or PostgreSQL (production).

## 🔐 Authentication

JWT-based authentication using Flask-JWT-Extended.

## 📝 Notes

- Frontend should be running on http://localhost:3000
- Backend runs on http://localhost:5000
- CORS is configured for frontend communication
