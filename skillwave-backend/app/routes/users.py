from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User

users_bp = Blueprint('users', __name__)

@users_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get user profile"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    return jsonify(user.to_dict()), 200

@users_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    data = request.get_json()
    
    if 'name' in data:
        user.name = data['name']
    if 'target_role' in data:
        user.target_role = data['target_role']
    if 'preferences' in data:
        user.preferences = data['preferences']
    
    db.session.commit()
    
    return jsonify(user.to_dict()), 200

@users_bp.route('/skills', methods=['POST'])
@jwt_required()
def add_skills():
    """Add skills to user profile"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    data = request.get_json()
    skills = data.get('skills', [])
    
    # Add new skills (avoid duplicates)
    existing_skills = set(s.lower() for s in user.skills)
    for skill in skills:
        if skill.lower() not in existing_skills:
            user.skills.append(skill)
    
    db.session.commit()
    
    return jsonify(user.to_dict()), 200

@users_bp.route('/skills/<skill>', methods=['DELETE'])
@jwt_required()
def remove_skill(skill):
    """Remove skill from user profile"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    # Remove skill (case-insensitive)
    user.skills = [s for s in user.skills if s.lower() != skill.lower()]
    
    db.session.commit()
    
    return jsonify(user.to_dict()), 200
