from app import db
from datetime import datetime

class SkillAnalytics(db.Model):
    """Store skill analytics snapshots"""
    __tablename__ = 'skill_analytics'
    
    id = db.Column(db.String(36), primary_key=True)
    data = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'data': self.data,
            'created_at': self.created_at.isoformat(),
        }
