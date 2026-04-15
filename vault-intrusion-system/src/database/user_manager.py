from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import User, SecurityEvent
from loguru import logger
import json
from datetime import datetime


class UserManager:
    def __init__(self, config):
        self.config = config
        self.engine = create_engine(config['database']['connection_string'])
        self.Session = sessionmaker(bind=self.engine)

    def add_user(self, username, email, password_hash=None, role="user", mfa_secret=None):
        """Add a new user to the system"""
        session = self.Session()
        try:
            # Check if user already exists
            existing_user = session.query(User).filter(
                (User.username == username) | (User.email == email)
            ).first()

            if existing_user:
                logger.warning(f"User already exists: {username}")
                return None

            user = User(
                username=username,
                email=email,
                password_hash=password_hash,
                role=role,
                mfa_secret=mfa_secret,
                created_at=datetime.utcnow(),
                is_active=True,
                is_verified=False
            )

            session.add(user)
            session.commit()
            logger.info(f"User added: {username}")
            return user

        except Exception as e:
            session.rollback()
            logger.error(f"Failed to add user: {e}")
            return None
        finally:
            session.close()

    def get_user(self, username):
        """Get user by username"""
        session = self.Session()
        try:
            user = session.query(User).filter(User.username == username).first()
            return user
        except Exception as e:
            logger.error(f"Failed to get user: {e}")
            return None
        finally:
            session.close()

    def get_all_users(self):
        """Get all users"""
        session = self.Session()
        try:
            users = session.query(User).all()
            return users
        except Exception as e:
            logger.error(f"Failed to get users: {e}")
            return []
        finally:
            session.close()

    def update_user(self, username, **kwargs):
        """Update user properties"""
        session = self.Session()
        try:
            user = session.query(User).filter(User.username == username).first()
            if not user:
                return False

            for key, value in kwargs.items():
                if hasattr(user, key):
                    setattr(user, key, value)

            session.commit()
            logger.info(f"User updated: {username}")
            return True

        except Exception as e:
            session.rollback()
            logger.error(f"Failed to update user: {e}")
            return False
        finally:
            session.close()

    def delete_user(self, username):
        """Delete user"""
        session = self.Session()
        try:
            user = session.query(User).filter(User.username == username).first()
            if not user:
                return False

            session.delete(user)
            session.commit()
            logger.info(f"User deleted: {username}")
            return True

        except Exception as e:
            session.rollback()
            logger.error(f"Failed to delete user: {e}")
            return False
        finally:
            session.close()

    def log_security_event(self, event_type, user_id=None, description="", risk_score=0.0):
        """Log security event"""
        session = self.Session()
        try:
            event = SecurityEvent(
                event_type=event_type,
                user_id=user_id,
                description=description,
                risk_score=risk_score,
                timestamp=datetime.utcnow()
            )

            session.add(event)
            session.commit()
            return event.id

        except Exception as e:
            session.rollback()
            logger.error(f"Failed to log security event: {e}")
            return None
        finally:
            session.close()