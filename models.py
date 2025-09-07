from datetime import datetime, date
from app import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_premium = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to usage records
    usage_records = db.relationship('UsageRecord', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Set password hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash"""
        return check_password_hash(self.password_hash, password)
    
    def get_daily_usage_count(self, target_date=None):
        """Get usage count for a specific date (default: today)"""
        if target_date is None:
            target_date = date.today()
        
        usage_record = UsageRecord.query.filter_by(
            user_id=self.id,
            date=target_date
        ).first()
        
        return usage_record.count if usage_record else 0
    
    def increment_usage(self, target_date=None):
        """Increment usage count for a specific date (default: today)"""
        if target_date is None:
            target_date = date.today()
        
        usage_record = UsageRecord.query.filter_by(
            user_id=self.id,
            date=target_date
        ).first()
        
        if usage_record:
            usage_record.count += 1
        else:
            usage_record = UsageRecord()
            usage_record.user_id = self.id
            usage_record.date = target_date
            usage_record.count = 1
            db.session.add(usage_record)
        
        db.session.commit()
        return usage_record.count
    
    def can_make_request(self):
        """Check if user can make an AI request"""
        if self.is_premium:
            return True
        
        daily_usage = self.get_daily_usage_count()
        return daily_usage < 5
    
    def get_remaining_requests(self):
        """Get remaining free requests for today"""
        if self.is_premium:
            return -1  # Unlimited
        
        daily_usage = self.get_daily_usage_count()
        return max(0, 5 - daily_usage)

class UsageRecord(db.Model):
    __tablename__ = 'usage_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    count = db.Column(db.Integer, default=0)
    
    # Ensure one record per user per date
    __table_args__ = (db.UniqueConstraint('user_id', 'date', name='_user_date_uc'),)

class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text, nullable=False)
    ai_engine = db.Column(db.String(50), nullable=False)  # 'chatgpt', 'deepseek', 'openrouter'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to user
    user = db.relationship('User', backref=db.backref('chat_messages', lazy=True))
