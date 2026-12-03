import datetime as dt

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(String(64), primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=lambda: dt.datetime.utcnow())


class Session(Base):
    __tablename__ = "sessions"

    token = Column(String(64), primary_key=True)
    user_id = Column(String(64), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=lambda: dt.datetime.utcnow())
    expires_at = Column(DateTime, default=lambda: dt.datetime.utcnow() + dt.timedelta(days=7))


class Space(Base):
    __tablename__ = "spaces"

    id = Column(String(64), primary_key=True)
    owner_id = Column(String(64), ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=lambda: dt.datetime.utcnow())


class Membership(Base):
    __tablename__ = "memberships"

    id = Column(String(64), primary_key=True)
    space_id = Column(String(64), ForeignKey("spaces.id"), nullable=False)
    user_id = Column(String(64), ForeignKey("users.id"), nullable=False)
    role = Column(String(32), default="member")
    created_at = Column(DateTime, default=lambda: dt.datetime.utcnow())

    __table_args__ = (Index("uq_membership_space_user", "space_id", "user_id", unique=True),)


class Comment(Base):
    __tablename__ = "comments"

    id = Column(String(64), primary_key=True)
    token = Column(String(64), nullable=False, index=True)
    block_id = Column(String(64), nullable=False)
    author = Column(String(255), default="Anonyme")
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: dt.datetime.utcnow())


class Project(Base):
    __tablename__ = "projects"

    id = Column(String(64), primary_key=True)
    owner_id = Column(String(64), ForeignKey("users.id"), nullable=True)
    space_id = Column(String(64), ForeignKey("spaces.id"), nullable=True)
    name = Column(String(255), nullable=False)
    module = Column(String(32), default="logiciel")
    brief_raw = Column(String(2048), default="")
    client_name = Column(String(255), default="")
    constraints_json = Column(JSON, default=dict)
    answers_json = Column(JSON, default=dict)
    blocks_json = Column(JSON, default=list)
    alerts_json = Column(JSON, default=list)
    share_token = Column(String(64), unique=True, default=None)
    share_mode = Column(String(32), default="private")
    created_at = Column(DateTime, default=lambda: dt.datetime.utcnow())
    updated_at = Column(DateTime, default=lambda: dt.datetime.utcnow())
