from app import db
from datetime import datetime

class Job(db.Model):
    """Job model - stores processed jobs from mining"""
    __tablename__ = 'jobs'
    
    id = db.Column(db.String(255), primary_key=True)  # job_id from mining
    title = db.Column(db.String(255), nullable=False, index=True)
    company = db.Column(db.String(255))
    location = db.Column(db.String(255))
    salary = db.Column(db.String(255))
    description = db.Column(db.Text)
    source = db.Column(db.String(50), index=True)  # 'LinkedIn', 'Indeed', 'GitHub'
    job_url = db.Column(db.String(1000), unique=True)
    extracted_skills = db.Column(db.JSON, default=[])
    skill_count = db.Column(db.Integer, default=0)
    skill_categories = db.Column(db.JSON, default={})
    scraped_date = db.Column(db.DateTime)
    synced_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'job_id': self.id,
            'title': self.title,
            'company': self.company,
            'location': self.location,
            'salary': self.salary,
            'description': self.description,
            'source': self.source,
            'job_url': self.job_url,
            'extracted_skills': self.extracted_skills,
            'skill_count': self.skill_count,
            'skill_categories': self.skill_categories,
            'scraped_date': self.scraped_date.isoformat() if self.scraped_date else None,
        }
