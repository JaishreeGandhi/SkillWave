from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User, Job
from sqlalchemy import or_, and_
import json
from pathlib import Path

jobs_bp = Blueprint('jobs', __name__)

def load_jobs_from_json():
    """Load jobs from processed data JSON"""
    try:
        data_dir = Path(__file__).parent.parent.parent.parent / 'Project_core_files' / 'data'
        processed_files = sorted(data_dir.glob('processed_data_*.json'), reverse=True)
        
        if not processed_files:
            return []

        with open(processed_files[0], 'r', encoding='utf-8') as f:
            data = json.load(f)

        return data.get('processed_jobs', [])
    except Exception as e:
        print(f"Error loading jobs: {e}")
        return []


def seed_jobs_from_json(limit: int = 100) -> int:
    """Seed the database from processed JSON if the table is empty."""
    if Job.query.count() > 0:
        return Job.query.count()

    jobs_data = load_jobs_from_json()
    inserted = 0

    for job_data in jobs_data[:limit]:
        if not Job.query.filter_by(id=job_data['job_id']).first():
            job = Job(
                id=job_data['job_id'],
                title=job_data['title'],
                company=job_data.get('company', 'N/A'),
                location=job_data.get('location', 'N/A'),
                salary=job_data.get('salary'),
                description=job_data.get('description'),
                source=job_data.get('source'),
                job_url=job_data.get('job_url'),
                extracted_skills=job_data.get('extracted_skills', []),
                skill_count=job_data.get('skill_count', 0),
                skill_categories=job_data.get('skill_categories', {}),
            )
            db.session.add(job)
            inserted += 1

    if inserted > 0:
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            inserted = 0

    return Job.query.count()

@jobs_bp.route('', methods=['GET'])
def get_jobs():
    """Get all jobs with pagination"""
    page = request.args.get('page', default=1, type=int)
    limit = request.args.get('limit', default=20, type=int)

    limit = min(limit, 100)  # Max limit is 100
    offset = (page - 1) * limit

    total = seed_jobs_from_json()

    jobs = Job.query.offset(offset).limit(limit).all()

    return jsonify({
        'data': [job.to_dict() for job in jobs],
        'total': total,
        'page': page,
        'limit': limit,
        'totalPages': (total + limit - 1) // limit
    }), 200

@jobs_bp.route('/<job_id>', methods=['GET'])
def get_job(job_id):
    """Get a specific job"""
    job = Job.query.get(job_id)

    if not job:
        return jsonify({'message': 'Job not found'}), 404

    return jsonify(job.to_dict()), 200

@jobs_bp.route('/search', methods=['POST'])
def search_jobs():
    """Advanced job search with filters"""
    data = request.get_json()

    page = data.get('page', 1)
    limit = min(data.get('limit', 20), 100)
    offset = (page - 1) * limit

    query_text = data.get('query', '')
    skills = data.get('skills', [])
    platforms = data.get('platforms', [])

    # Seed from processed JSON if the local database was cleared
    seed_jobs_from_json()

    query = Job.query

    # Filter by search string
    if query_text:
        search_filter = f"%{query_text}%"
        query = query.filter(or_(Job.title.ilike(search_filter), Job.description.ilike(search_filter)))

    # Filter by platforms
    if platforms:
        query = query.filter(Job.source.in_(platforms))

    # Filter by skills
    if skills:
        # Find jobs that contain any of the specified skills
        skill_filters = []
        for skill in skills:
            skill_lower = skill.lower()
            skill_filters.append(
                db.cast(Job.extracted_skills, db.String).ilike(f'%"{skill_lower}"%')
            )

        if skill_filters:
            query = query.filter(or_(*skill_filters))

    total = query.count()
    jobs = query.offset(offset).limit(limit).all()

    return jsonify({
        'data': [job.to_dict() for job in jobs],
        'total': total,
        'page': page,
        'limit': limit,
        'totalPages': (total + limit - 1) // limit
    }), 200

@jobs_bp.route('/<job_id>/apply', methods=['POST'])
@jwt_required()
def apply_job(job_id):
    """Apply to a job"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'message': 'User not found'}), 404

    job = Job.query.get(job_id)

    if not job:
        return jsonify({'message': 'Job not found'}), 404

    # TODO: Store application in database

    return jsonify({
        'message': 'Application submitted successfully',
        'job_id': job_id,
        'applied_at': str(__import__('datetime').datetime.utcnow())
    }), 200
