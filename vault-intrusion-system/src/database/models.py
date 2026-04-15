from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import json
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Boolean, Text, LargeBinary
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import json

Base = declarative_base()


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(128))
    role = Column(String(20), default='user')  # admin, user, viewer
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)

    # AI Authentication Fields
    facial_encoding = Column(Text)  # JSON encoded facial features
    behavioral_profile = Column(Text)  # JSON encoded behavioral patterns
    mfa_secret = Column(String(32))
    last_login = Column(DateTime)
    login_attempts = Column(Integer, default=0)

    # Permissions
    permissions = Column(Text)  # JSON encoded permissions
    vault_access_level = Column(String(20), default='restricted')  # full, restricted, none


class UserSession(Base):
    __tablename__ = 'user_sessions'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    session_token = Column(String(128), unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
    is_active = Column(Boolean, default=True)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    last_activity = Column(DateTime, default=datetime.utcnow)


# ... rest of existing models ...

Base = declarative_base()


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    mfa_secret = Column(String(32))
    facial_embedding = Column(Text)  # JSON encoded facial features
    behavioral_profile = Column(Text)  # JSON encoded behavioral data


class SecurityEvent(Base):
    __tablename__ = 'security_events'

    id = Column(Integer, primary_key=True)
    event_type = Column(String(50), nullable=False)  # login, access, anomaly, intrusion
    user_id = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow)
    risk_score = Column(Float)
    description = Column(Text)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    resolved = Column(Boolean, default=False)


class BehavioralData(Base):
    __tablename__ = 'behavioral_data'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    keystroke_features = Column(Text)  # JSON encoded
    mouse_features = Column(Text)  # JSON encoded
    temporal_features = Column(Text)  # JSON encoded
    anomaly_score = Column(Float)


class SystemLog(Base):
    __tablename__ = 'system_logs'

    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    level = Column(String(20))  # INFO, WARNING, ERROR, CRITICAL
    component = Column(String(50))
    message = Column(Text)
    details = Column(Text)  # JSON encoded additional data


class BlockchainLog(Base):
    __tablename__ = 'blockchain_logs'

    id = Column(Integer, primary_key=True)
    previous_hash = Column(String(64))
    current_hash = Column(String(64), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    event_data = Column(Text)  # JSON encoded security event
    nonce = Column(Integer)


def init_database(connection_string="sqlite:///data/sentinel_vault.db"):
    """Initialize database and create tables"""
    engine = create_engine(connection_string)
    Base.metadata.create_all(engine)
    return engine


def get_session(engine):
    """Create database session"""
    Session = sessionmaker(bind=engine)
    return Session()