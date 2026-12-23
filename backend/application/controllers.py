import os
from datetime import datetime
from flask import jsonify, request
from flask import current_app as app
from flask_security import SQLAlchemyUserDatastore
from sqlalchemy import or_
from flask_security.utils import verify_password, hash_password
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from .models import User, Role, ParkingLot, ParkingSpot, ReservedSpots
from .database import db
from .cache import cache

userdatastore = SQLAlchemyUserDatastore(db, User, Role)


def user_cache_key():
    # Cache each response per logged-in user, so one user's cached data
    # (or an admin-only response) is never served to another user.
    return f"view:{request.full_path}:user:{get_jwt_identity()}"


@app.route('/api/login', methods=['POST'])
def login():
    data=request.get_json()
    uname=data.get('uname').lower()
    password=data.get('password')
    user=userdatastore.find_user(username=uname)
    
    if user and verify_password(password, user.password):
        token=create_access_token(identity=str(user.id))
        return jsonify(access_token=token), 200
    else:
        return jsonify(message="Invalid username or password!"), 401

@app.route('/api/userinfo', methods=['GET'])
@jwt_required()
def userinfo():
    logged_user = get_jwt_identity()
    user = userdatastore.find_user(id=logged_user)
    
    if not user:
        return jsonify(message="User not found!"), 404
    
    return jsonify(user=user.toDict()), 200

@app.route('/api/edit_profile', methods=['POST'])
@jwt_required()
def edit_profile():
    logged_user = get_jwt_identity()
    user = userdatastore.find_user(id=logged_user)
    if not user:
        return jsonify(message="User not found!"), 404
    data=request.get_json()
    fname=data.get('fullname')
    address=data.get('address')
    ucity=data.get('city')
    pincode=int(data.get('pincode'))
    password=data.get('con_password')
    if user and verify_password(password, user.password):
        user.full_name =fname
        user.address = address
        user.user_city = ucity
        user.pin_code = pincode
        db.session.commit()
        return jsonify(message="Successfully edited"), 200
    else:
        return jsonify(message="Password is wrong!"), 400
    
@app.route('/api/change_password', methods=['POST'])
@jwt_required()
def change_password():
    logged_user = get_jwt_identity()
    user = userdatastore.find_user(id=logged_user)
    if not user:
        return jsonify(message="User not found!"), 404
    data=request.get_json()
    old_pw = data.get('old_password')
    new_pw = data.get('new_password')
    new2_pw = data.get('new2_password')
    if user and verify_password(old_pw, user.password):
        if new_pw == new2_pw :
            hashed_pw = hash_password(new_pw)
            user.password = hashed_pw
            db.session.commit()
            return jsonify(message="Successfully edited"), 200
        else:
            return jsonify(message="New passwords are not matching!"), 400
    else:
        return jsonify(message="Password is wrong!"), 400

@app.route('/api/register', methods=['POST'])
def register():
    data=request.get_json()
    uname=data.get('uname').lower()
    fname=data.get('fname')
    email=data.get('email')
    password=data.get('password')
    hashed_password=hash_password(password)
    address=data.get('address')
    ucity=data.get('ucity')
    pincode=int(data.get('pincode'))
    fs_uniquifier=f"{email}_{os.urandom(8).hex()}"
    roles_id=0
    if userdatastore.find_user(username=uname):
        return jsonify(message="This username is already taken! Please use another username!"), 400

    if userdatastore.find_user(email=email):
        return jsonify(message="This email is already registered! Please use another email!"), 400
    user=User(username=uname,full_name=fname,email=email,roles_id=roles_id,password=hashed_password,address=address,user_city=ucity,pin_code=pincode,fs_uniquifier=fs_uniquifier)
    db.session.add(user)
    db.session.commit()
    return jsonify(message="User successfully created"), 201

@app.route('/api/parkinglots', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, key_prefix=user_cache_key)
def get_parking_lots():
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if not user:
        return jsonify(message="Forbidden"),403
    parking_lots=ParkingLot.query.all()
    
    parking_lots_list=[lot.toDict() for lot in parking_lots]
    if parking_lots_list:
        return jsonify(parking_lots_list), 200
    return jsonify(message="There is no parking lot in the application!"), 404

@app.route('/api/parkinglots', methods=['POST'])
@jwt_required()
def create_parking_lots():
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if user.roles_id != 1:
        return jsonify(message="Admin Only! Forbidden for the users!"), 403
    data=request.get_json()
    lotname=data.get('lotname')
    price=int(data.get('price'))
    address=data.get('address')
    l_city=data.get('l_city')
    p_code=int(data.get('p_code'))
    max_spots=int(data.get('max_spots'))
    
    new_lot = ParkingLot(prime_location_name=lotname,price=price,address=address,lot_city=l_city,pin_code=p_code,max_num_of_spots=max_spots)
    
    db.session.add(new_lot)
    db.session.commit()
    
    for i in range(1,max_spots+1):
        new_spot = ParkingSpot(spot_number=i, spot_lot_id=new_lot.parking_lot_id)
        db.session.add(new_spot)
    db.session.commit()
    cache.delete('view//api/parkinglots')
    return jsonify(message="Parking lot successfully created!"), 201

@app.route('/api/parkinglots/<lotid>', methods=['PUT'])
@jwt_required()
def edit_parking_lots(lotid):
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if user.roles_id != 1:
        return jsonify(message="Admin Only! Forbidden for the users!"), 403
    
    parking_lot=ParkingLot.query.filter_by(parking_lot_id=lotid).first()
    current_no_of_spots = parking_lot.max_num_of_spots
    data=request.get_json()
    parking_lot.prime_location_name=data.get('lotname')
    parking_lot.price=float(data.get('price'))
    parking_lot.address=data.get('address')
    parking_lot.lot_city=data.get('l_city')
    parking_lot.pin_code=int(data.get('p_code'))
    parking_lot.max_num_of_spots=int(data.get('max_spots'))
    if int(current_no_of_spots) < int(parking_lot.max_num_of_spots):
        edited_num_of_spots = int(parking_lot.max_num_of_spots) - int(current_no_of_spots)
        for no in range(int(edited_num_of_spots)):
            spot_number = current_no_of_spots+no+1
            check_passive_spot =ParkingSpot.query.filter_by(spot_lot_id=lotid).filter_by(is_active=False).first()
            if check_passive_spot:
                check_passive_spot.is_active=True
            else:
                new_spot = ParkingSpot(spot_number=spot_number, spot_lot_id=parking_lot.parking_lot_id)
                db.session.add(new_spot)
        db.session.commit()
        cache.delete('view//api/parkinglots')
        return jsonify(message="Parking lot edited successfully!"), 200
    if int(current_no_of_spots) > int(parking_lot.max_num_of_spots):
        edited_num_of_spots = int(current_no_of_spots) - int(parking_lot.max_num_of_spots)
        available_spots=len(ParkingSpot.query.filter_by(spot_lot_id=lotid).filter_by(status_code='A').filter_by(is_active=True).all())
        if available_spots < edited_num_of_spots:
            return jsonify(message='You can not decrease maximum number of spot capacity to {} when there is only {} available spots! You can not delete occupied stores!'.format(parking_lot.max_num_of_spots,available_spots)), 400

        for no in range(int(edited_num_of_spots)):
            decrease_spot=ParkingSpot.query.filter_by(spot_lot_id=lotid).filter_by(is_active=True).filter_by(status_code='A').order_by(ParkingSpot.spot_number.desc()).first()
            decrease_spot.is_active=False
        db.session.commit()
        cache.delete('view//api/parkinglots')
        return jsonify(message="Parking lot edited successfully!"), 200
    db.session.commit()
    cache.delete('view//api/parkinglots')
    return jsonify(message="Parking lot edited successfully!"), 200

    
@app.route('/api/parkinglots/<lotid>', methods=['DELETE'])
@jwt_required()
def delete_parking_lots(lotid):
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if user.roles_id != 1:
        return jsonify(message="Admin Only! Forbidden for the users!"), 403
    parking_lot=ParkingLot.query.filter_by(parking_lot_id=lotid).first()
    parking_spots = ParkingSpot.query.filter_by(spot_lot_id=lotid).all()
    for spot in parking_spots:
        if spot.status_code == 'O':
            return jsonify(message="You can not delete this lot when at least one of the spot occupied!"), 400
    parking_lot.is_active = False
    for spot in parking_spots:
        spot.is_active=False
    db.session.commit()
    cache.delete('view//api/parkinglots')
    return jsonify(message="Parking lot deleted successfully!"), 200

@app.route('/api/increase_parking_spot/<lot_id>', methods=['PUT'])
@jwt_required()
def increase_parking_spot(lot_id):
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if user.roles_id != 1:
        return jsonify(message="Admin Only! Forbidden for the users!"), 403
    parking_lot = ParkingLot.query.filter_by(parking_lot_id=lot_id).first()
    active_parking_spot=ParkingSpot.query.filter_by(spot_lot_id=lot_id).filter_by(is_active=True).all()
    if len(active_parking_spot)>=parking_lot.max_num_of_spots:
        return jsonify(message='This parking lot reached its maximum capacity! For increasing parking spots, please edit max number of parking spot capacity!'),400
    parking_spot =  ParkingSpot.query.filter_by(spot_lot_id=lot_id).filter_by(is_active=False).first()
    if parking_spot:
        parking_spot.is_active=True
        db.session.commit()
        cache.delete('view//api/parkinglots')
        return jsonify(message="Number of Spot increased successfully!"), 200
    else:
        spot_number = int(parking_lot.max_num_of_spots) + 1
        new_spot = ParkingSpot(spot_number=spot_number, spot_lot_id=parking_lot.parking_lot_id)
        db.session.add(new_spot)
        db.session.commit()
        cache.delete('view//api/parkinglots')
        return jsonify(message="Number of Spot increased successfully!"), 200
    
@app.route('/api/decrease_parking_spot/<lot_id>', methods=['PUT'])
@jwt_required()
def decrease_parking_spot(lot_id):
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if user.roles_id != 1:
        return jsonify(message="Admin Only! Forbidden for the users!"), 403
    parking_spot = ParkingSpot.query.filter_by(spot_lot_id=lot_id).filter_by(is_active=True).filter_by(status_code='A').order_by(ParkingSpot.spot_number.desc()).first()
    if parking_spot:
        parking_spot.is_active=False
        db.session.commit()
        cache.delete('view//api/parkinglots')
        return jsonify(message="Number of Spot decreased successfully!"), 200
    else:
        return jsonify(message="All parking spots are occupied! You can not decrease number of spots!"), 400
    
@app.route('/api/parking_lots/<int:lot_id>', methods=['GET'])
@jwt_required()
def view_parking_lot(lot_id):
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if user.roles_id != 1:
        return jsonify(message="Admin Only! Forbidden for the users!"), 403
    lot=ParkingLot.query.filter_by(parking_lot_id=lot_id).first()
    if not lot:
        return jsonify(message="There is no such parking lot!"), 404
    return jsonify(lot.toDict()), 200

@app.route('/api/get_users', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, key_prefix=user_cache_key)
def get_user():
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if user.roles_id != 1:
        return jsonify(message="Admin Only! Forbidden for the users!"), 403
    users=User.query.all()
    
    user_list=[user.toDict() for user in users]
    if user_list:
        return jsonify(user_list), 200
    return jsonify(message="There is no registered user in the application!"), 404

@app.route('/api/admin_search', methods=['GET'])
@jwt_required()
def admin_search():
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if user.roles_id != 1:
        return jsonify(message="Admin Only! Forbidden for the users!"), 403
    query = request.args.get('q', '').strip()
    search_term = f"%{query}%"
    search_type = request.args.get('type', 'parking_lot')
    search_category = request.args.get('category', '')
    if not query:
        return jsonify(message="Please enter a valid searching term."), 400
    
    if search_type == 'parking_lot':
        if search_category == 'clot_city':
            search_query = ParkingLot.query.filter(ParkingLot.lot_city.ilike(search_term)).all()
        elif search_category == 'clot_name':
            search_query = ParkingLot.query.filter(ParkingLot.prime_location_name.ilike(search_term)).all()
        elif search_category == 'clot_id':
            search_query = ParkingLot.query.filter(ParkingLot.parking_lot_id.ilike(search_term)).all()
        elif search_category == 'clot_address':
            search_query = ParkingLot.query.filter(ParkingLot.address.ilike(search_term)).all()
        elif search_category == 'clot_pincode':
            search_query = ParkingLot.query.filter(ParkingLot.pin_code.ilike(search_term)).all()
        elif search_category == 'clot_price':
            search_query = ParkingLot.query.filter(ParkingLot.price.ilike(search_term)).all()
        else:
            return jsonify(message="Please choose a search category"), 400
        results = [lot.toDict() for lot in search_query]
    
    elif search_type == 'user':
        roles_id=0
        if search_category == 'cu_city':
            search_query = User.query.filter(User.user_city.ilike(search_term)).all()
        elif search_category == 'cu_name':
            search_query = User.query.filter(User.full_name.ilike(search_term)).all()
        elif search_category == 'cu_username':
            search_query = User.query.filter(User.username.ilike(search_term)).all()
        elif search_category == 'cu_id':
            search_query = User.query.filter(User.id.ilike(search_term)).filter(User.roles_id==roles_id).all()
        elif search_category == 'cu_pincode':
            search_query = User.query.filter(User.pin_code.ilike(search_term)).all()
        elif search_category == 'cu_address':
            search_query = User.query.filter(User.address.ilike(search_term)).all()
        elif search_category == 'cu_email':
            search_query = User.query.filter(User.email.ilike(search_term)).all()
        else:
            return jsonify(message="Please choose a search category"), 400
        
        results = [user.toDict() for user in search_query]
        
    return jsonify(results=results, count=len(results)), 200
    
    
@app.route('/api/reserve/<lot_id>/<spot_id>', methods=['POST'])
@jwt_required()
def reserve_a_spot(lot_id,spot_id):
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if not user:
        return jsonify(message="Forbidden"),403
    parking_lot=ParkingLot.query.filter_by(parking_lot_id=lot_id).first()
    parking_spot = ParkingSpot.query.filter_by(parking_spot_id=spot_id).first()    
    data=request.get_json()
    veh_no = data.get('vehicle_no')
    reservation = ReservedSpots(spot_id=spot_id,user_id=user.id, parking_cost=parking_lot.price, vehicle_no=veh_no)
    parking_spot.status_code='O'
    db.session.add(reservation)
    db.session.commit()
    cache.delete('view//api/parkinglots')
    cache.delete('view//api/user_reservations')
    return jsonify(message="Reservation completed successfully"),200   

@app.route('/api/user_reservations', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, key_prefix=user_cache_key)
def user_reservations():
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if not user:
        return jsonify(message="Forbidden"),403
    
    reservations = ReservedSpots.query.filter_by(user_id=user.id).all()
    reservations_list=[reservation.toDict() for reservation in reservations]
    if reservations_list:
        return jsonify(reservations_list), 200
    return jsonify(message="You have no reservations in the application!"), 404

@app.route('/api/all_reservations', methods=['GET'])
@jwt_required()
def admin_all_reservations():
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if user.roles_id != 1:
        return jsonify(message="Forbidden"),403
    
    reservations = ReservedSpots.query.all()
    reservations_list=[reservation.toDict() for reservation in reservations]
    if reservations_list:
        return jsonify(reservations_list), 200
    return jsonify(message="Not Found"), 404

@app.route('/api/user_reservations/<userid>', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, key_prefix=user_cache_key)
def admin_user_reservations(userid):
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if user.roles_id != 1:
        return jsonify(message="Forbidden"),403
    
    reservations = ReservedSpots.query.filter_by(user_id=userid).all()
    reservations_list=[reservation.toDict() for reservation in reservations]
    if reservations_list:
        return jsonify(reservations_list), 200
    return jsonify(message="ID: #{} user  have no reservations in the application!".format(userid)), 404

@app.route('/api/release_reservation/<reserve_id>', methods=['POST'])
@jwt_required()
def release_reservation(reserve_id):
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if not user:
        return jsonify(message="Forbidden"),403
    reserved_spot=ReservedSpots.query.filter_by(reserve_id=reserve_id).first()
    parking_spot=ParkingSpot.query.filter_by(parking_spot_id=reserved_spot.spot_id).first()
    current_time=datetime.utcnow()
    booking_hours=int((current_time-reserved_spot.parking_timestamp).total_seconds()/3600)+1
    
    reserved_spot.leaving_timestamp = current_time
    parking_spot.status_code='A'
    reserved_spot.total_fee = booking_hours*reserved_spot.parking_cost
    db.session.commit()
    cache.delete('view//api/user_reservations')
    cache.delete('view//api/parkinglots')
    return jsonify(message="Reservation released successfully"),200

@app.route('/api/lot_reservations/<lotid>', methods=['GET'])
@jwt_required()
def lot_reservations(lotid):
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if user.roles_id != 1:
        return jsonify(message="Forbidden"),403
 
    spots = ParkingSpot.query.filter_by(spot_lot_id=lotid).all()
    
    res_list = []
    for spot in spots:
        reservations = ReservedSpots.query.filter_by(spot_id=spot.parking_spot_id).all()
        if reservations:
            for reservation in reservations:
                res_dict = reservation.toDict()
                res_dict["spot_no"]=spot.spot_number
                username=User.query.filter_by(id=reservation.user_id).first().username
                res_dict["username"]=username
                res_list.append(res_dict)
    return jsonify(res_list), 200
    
@app.route('/api/user_search', methods=['GET'])
@jwt_required()
def user_search():
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if not user:
        return jsonify(message="Forbidden"),403
    query = request.args.get('q', '').strip()
    search_term = f"%{query}%"
    search_category = request.args.get('category', '')
    if not query:
        return jsonify(message="Please enter a valid searching term."), 400
    
    if search_category == 'clot_city':
        search_query = ParkingLot.query.filter(ParkingLot.lot_city.ilike(search_term)).all()
    elif search_category == 'clot_name':
        search_query = ParkingLot.query.filter(ParkingLot.prime_location_name.ilike(search_term)).all()
    elif search_category == 'clot_id':
        search_query = ParkingLot.query.filter(ParkingLot.parking_lot_id.ilike(search_term)).all()
    elif search_category == 'clot_address':
        search_query = ParkingLot.query.filter(ParkingLot.address.ilike(search_term)).all()
    elif search_category == 'clot_pincode':
        search_query = ParkingLot.query.filter(ParkingLot.pin_code.ilike(search_term)).all()
    elif search_category == 'clot_minprice':
        try:
            price_value = float(query)
            search_query = ParkingLot.query.filter(ParkingLot.price >= price_value).all()
        except ValueError:
            return jsonify(message="Please enter a valid price"), 400
    elif search_category == 'clot_maxprice':
        try:
            price_value = float(query)
            search_query = ParkingLot.query.filter(ParkingLot.price <= price_value).all()
        except ValueError:
            return jsonify(message="Please enter a valid price"), 400
    else:
        return jsonify(message="Please choose a search category"), 400
    
    results = [lot.toDict() for lot in search_query]
    return jsonify(results=results, count=len(results)), 200

@app.route('/api/export_csv', methods=['POST'])
@jwt_required()
def export_csv():
    logged_user = get_jwt_identity()
    user=userdatastore.find_user(id=logged_user)
    if not user:
        return jsonify(message="Forbidden"),403
    
    from .tasks import export_reservations_csv
    
    export_reservations_csv.delay(logged_user)
    
    return jsonify(message="Your request taken. We will notify you via email when report is ready."), 202
    