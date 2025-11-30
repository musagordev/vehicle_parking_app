from .database import db
from datetime import datetime
from flask_security import UserMixin, RoleMixin


class Role(db.Model, RoleMixin):
    __tablename__='roles'
    id=db.Column(db.Integer, primary_key=True)
    rolename=db.Column(db.String, unique=True)
    
    
class User(db.Model, UserMixin):
    __tablename__ = 'user'
    id = db.Column(db.Integer, autoincrement=True, primary_key=True)
    username = db.Column(db.String, unique=True, nullable=False)
    full_name= db.Column(db.String, nullable=False)
    email = db.Column(db.String, unique=True, nullable=False)
    password = db.Column(db.String, nullable=False)
    address = db.Column(db.String)
    user_city = db.Column(db.String)
    pin_code = db.Column(db.String)
    active = db.Column(db.Boolean(), default=True)

    fs_uniquifier = db.Column(db.String, unique=True, nullable=False)
    roles_id = db.Column(db.Integer, db.ForeignKey('roles.id'))
    role = db.relationship('Role', backref=db.backref('role_users'))    
    
    def toDict(self):
        return{
            "id":self.id,
            "username":self.username,
            "full_name":self.full_name,
            "email":self.email,
            "address":self.address,
            "user_city":self.user_city,
            "pin_code":self.pin_code,
            "roles_id": self.roles_id
        }

class ParkingLot(db.Model):
    __tablename__ = 'parking_lot'
    parking_lot_id = db.Column(db.Integer, autoincrement=True, primary_key=True)
    prime_location_name = db.Column(db.String, nullable=False, unique=True)
    price = db.Column(db.Numeric(precision=10, scale=2), nullable=False)
    address = db.Column(db.String)
    lot_city=db.Column(db.String)
    pin_code = db.Column(db.String)
    max_num_of_spots = db.Column(db.Integer, default=1)
    is_active= db.Column(db.Boolean, default=True)
    
    spots = db.relationship('ParkingSpot', backref='p_lot', cascade="all, delete-orphan")

    def toDict(self):
        return{
            "parking_lot_id":self.parking_lot_id,
            "prime_location_name":self.prime_location_name,
            "price":self.price,
            "address":self.address,
            "lot_city":self.lot_city,
            "pin_code":self.pin_code,
            "max_num_of_spots":self.max_num_of_spots,
            "is_active":self.is_active,
            "parkingspots":[spot.toDict() for spot in self.spots]
        }

class ParkingSpot(db.Model):
    __tablename__ = 'parking_spot'
    parking_spot_id = db.Column(db.Integer, autoincrement=True, primary_key=True)
    spot_lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.parking_lot_id'), nullable=False)
    spot_number = db.Column(db.Integer, nullable=False)
    status_code = db.Column(db.String(1), default='A')
    is_active= db.Column(db.Boolean, default=True)
    
    reserved = db.relationship('ReservedSpots', backref='p_spot')
    
    def toDict(self):
        return{
            "parking_spot_id":self.parking_spot_id,
            "spot_lot_id":self.spot_lot_id,
            "spot_number":self.spot_number,
            "status_code":self.status_code,
            "is_active":self.is_active,
        }

class ReservedSpots(db.Model):
    reserve_id = db.Column(db.Integer, autoincrement=True, primary_key=True)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.parking_spot_id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    parking_timestamp = db.Column(db.DateTime, default=datetime.utcnow())
    leaving_timestamp = db.Column(db.DateTime, nullable=True)
    parking_cost = db.Column(db.Float)
    total_fee=db.Column(db.Float)
    vehicle_no = db.Column(db.String, nullable=False)
    
    user = db.relationship('User', backref='reservations')

    def toDict(self):
        return{
            "reserve_id":self.reserve_id,
            "spot_id":self.spot_id,
            "user_id":self.user_id,
            "parking_timestamp":self.parking_timestamp,
            "leaving_timestamp":self.leaving_timestamp,
            "parking_cost":self.parking_cost,
            "total_fee":self.total_fee,
            "vehicle_no":self.vehicle_no,        
            "username": self.user.username,
            "location_name": self.p_spot.p_lot.prime_location_name
        }