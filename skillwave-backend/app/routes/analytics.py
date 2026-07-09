from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import Job, SkillAnalytics, User
from sqlalchemy import func
import json
from pathlib import Path
from collections import Counter
import uuid
import sys

CORE_ANALYSIS_DIR = Path(__file__).resolve().parents[3] / 'Project_core_files' / 'src'
if str(CORE_ANALYSIS_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_ANALYSIS_DIR))

from analysis.trend_analysis import TrendAnalyser, TrendConfig

analytics_bp = Blueprint('analytics', __name__)

def load_analytics_from_json():
    """Load analytics from processed data JSON"""
    try:
        data_dir = Path(__file__).parent.parent.parent.parent / 'Project_core_files' / 'data'
        processed_files = sorted(data_dir.glob('processed_data_*.json'), reverse=True)
        
        if not processed_files:
            return None
        
        with open(processed_files[0], 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return data.get('job_skill_analysis', {})
    except Exception as e:
        print(f"Error loading analytics: {e}")
        return None


def load_forecasting_from_core():
    """Load forecasting output from the Project_core_files analysis pipeline."""
    try:
        data_dir = Path(__file__).resolve().parents[3] / 'Project_core_files' / 'data'
        analyser = TrendAnalyser(TrendConfig(data_dir=str(data_dir)))
        return analyser.analyse_trends()
    except Exception as e:
        print(f"Error loading forecasting: {e}")
        return None

@analytics_bp.route('/skills', methods=['GET'])
def get_skill_analytics():
    """Get skill analytics and demand insights"""
    # Try to load from database first
    analytics = SkillAnalytics.query.order_by(SkillAnalytics.created_at.desc()).first()
    
    if analytics:
        return jsonify(analytics.data), 200
    
    # Load from JSON if available
    analytics_data = load_analytics_from_json()
    
    if analytics_data:
        # Cache in database
        cached = SkillAnalytics(
            id=str(uuid.uuid4()),
            data=analytics_data
        )
        from app import db
        db.session.add(cached)
        db.session.commit()
        
        return jsonify(analytics_data), 200
    
    # Compute from database
    jobs = Job.query.all()
    
    if not jobs:
        return jsonify({'message': 'No data available'}), 404
    
    all_skills = []
    for job in jobs:
        all_skills.extend(job.extracted_skills)
    
    skill_counts = Counter(all_skills)
    top_skills = [
        {
            'skill': skill,
            'display_name': skill.title(),
            'count': count,
            'percentage': round(count / len(jobs) * 100, 1),
            'category': 'Data'
        }
        for skill, count in skill_counts.most_common(30)
    ]
    
    return jsonify({
        'top_skills': top_skills,
        'unique_skills_found': len(skill_counts),
        'total_skill_mentions': len(all_skills),
        'avg_skills_per_item': round(len(all_skills) / len(jobs), 2) if jobs else 0
    }), 200

@analytics_bp.route('/skill-gap', methods=['POST'])
@jwt_required()
def get_skill_gap():
    """Get skill gap analysis"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    data = request.get_json()
    user_skills = set(s.lower() for s in data.get('skills', []))
    target_role = data.get('targetRole', '')
    
    # Find jobs for the target role
    jobs = Job.query.filter(
        Job.title.ilike(f'%{target_role}%')
    ).all()
    
    if not jobs:
        return jsonify({'message': 'No jobs found for target role'}), 404
    
    # Compute required skills
    required_skills = set()
    for job in jobs:
        required_skills.update(s.lower() for s in job.extracted_skills)
    
    # Compute gap
    gap_skills = required_skills - user_skills
    matching_skills = user_skills & required_skills
    
    return jsonify({
        'user_skills': list(user_skills),
        'required_skills': list(required_skills),
        'matching_skills': list(matching_skills),
        'gap_skills': list(gap_skills),
        'coverage_percentage': round(len(matching_skills) / len(required_skills) * 100, 1) if required_skills else 0,
        'job_count': len(jobs)
    }), 200

@analytics_bp.route('/trending', methods=['GET'])
def get_trending_skills():
    """Get trending skills by source"""
    limit = request.args.get('limit', default=10, type=int)
    
    jobs = Job.query.filter(Job.source == 'Indeed').all()
    
    all_skills = []
    for job in jobs:
        all_skills.extend(job.extracted_skills)
    
    skill_counts = Counter(all_skills)
    trending = [
        {
            'skill': skill,
            'display_name': skill.title(),
            'count': count,
            'trend': '+' + str(count % 10)  # Mock trend
        }
        for skill, count in skill_counts.most_common(limit)
    ]
    
    return jsonify({'trending_skills': trending}), 200

@analytics_bp.route('/platforms', methods=['GET'])
def get_platform_distribution():
    """Get job distribution by platform"""
    platforms = Job.query.with_entities(Job.source, func.count(Job.id)).group_by(Job.source).all()
    
    total = sum(count for _, count in platforms)
    
    distribution = [
        {
            'platform': platform,
            'count': count,
            'percentage': round(count / total * 100, 1)
        }
        for platform, count in platforms
    ]
    
    return jsonify({'platforms': distribution}), 200


@analytics_bp.route('/forecasting', methods=['GET'])
def get_forecasting():
    """Get forecasting and trend analysis data from the core pipeline."""
    forecast_data = load_forecasting_from_core()

    if not forecast_data:
        jobs = Job.query.all()

        if not jobs:
            return jsonify({'message': 'No forecasting data available'}), 404

        all_skills = []
        for job in jobs:
            all_skills.extend(job.extracted_skills)

        skill_counts = Counter(all_skills)
        top_skills = [
            {'skill': skill, 'count': count, 'category': 'Other'}
            for skill, count in skill_counts.most_common(10)
        ]

        return jsonify({
            'metadata': {
                'generated_at': __import__('datetime').datetime.now().isoformat(),
                'source': 'database_fallback',
            },
            'top_skills': top_skills,
            'monthly_series': {},
            'source_skill_counts': {},
            'category_distribution': {},
            'rising_skills': [],
            'declining_skills': [],
        }), 200

    monthly_series = forecast_data.get('monthly_series', {})
    ranked_skills = forecast_data.get('top_skills', [])

    rising_skills = []
    declining_skills = []

    for skill in ranked_skills:
        series = monthly_series.get(skill['skill'], [])
        if len(series) >= 2:
            delta = series[-1]['count'] - series[0]['count']
            if delta >= 0:
                rising_skills.append({**skill, 'change': delta, 'direction': 'rising'})
            else:
                declining_skills.append({**skill, 'change': delta, 'direction': 'declining'})

    return jsonify({
        'metadata': forecast_data.get('metadata', {}),
        'top_skills': ranked_skills,
        'monthly_series': monthly_series,
        'source_skill_counts': forecast_data.get('source_skill_counts', {}),
        'category_distribution': forecast_data.get('category_distribution', {}),
        'rising_skills': rising_skills,
        'declining_skills': declining_skills,
    }), 200
