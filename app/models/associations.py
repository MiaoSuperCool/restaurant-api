from sqlalchemy import Table, ForeignKey, Column, Integer

from app.db.base import Base

staff_role = Table(
    'staff_role', Base.metadata,
    Column('staff_id', Integer, ForeignKey('staff.id', ondelete='CASCADE'), primary_key=True),
    Column('role_id', Integer, ForeignKey('role.id', ondelete='CASCADE'), primary_key=True),
)


role_permission = Table(
    'role_permission', Base.metadata,
    Column('role_id', Integer, ForeignKey('role.id', ondelete='CASCADE'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permission.id', ondelete='CASCADE'), primary_key=True),
)