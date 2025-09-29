from flask import Blueprint, request, jsonify, session
from models import db, bcrypt, User
from werkzeug.utils import secure_filename
import os

auth = Blueprint('auth', __name__)


UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@auth.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    firstName = data['firstName']
    lastName = data['lastName']
    email = data['email']
    password = data['password']
    confirm_password = data['confirm_password']
    gender = data['gender']
    date_of_birth = data['date_of_birth']
    
    if password != confirm_password:
        return jsonify({"msg": "Passwords do not match"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"msg": "Email already exists"}), 400

    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    user = User(firstName=firstName, lastName=lastName, email=email, password=hashed_password, gender=gender, date_of_birth=date_of_birth)
    db.session.add(user)
    db.session.commit()
    session['user_id'] = user.id
    return jsonify({"msg": "User created successfully"}), 201


@auth.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    user = User.query.filter_by(email=email).first()

    if user and bcrypt.check_password_hash(user.password, password):
        session['user_id'] = user.id
        return jsonify({"msg": "Login successful"}), 200
    else:
        return jsonify({"msg": "Invalid email or password"}), 401

@auth.route('/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({"msg": "Logout successful"}), 200

@auth.route('/user', methods=['GET'])
def get_user():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"msg": "Not logged in"}), 401

    user = User.query.get(user_id)
    if not user:
        return jsonify({"msg": "User not found"}), 404

    return jsonify({
        'firstName': user.firstName,
        'middleNames': user.middleNames,
        'lastName': user.lastName,
        'email': user.email,
        'gender': user.gender,
        'date_of_birth': user.date_of_birth,
        'company': user.company,
        'job_title': user.job_title,
        'profile_photo': user.profile_photo
    })


@auth.route('/check_session', methods=['GET'])
def check_session():
    if 'user_id' in session:
        return jsonify({'authenticated': True})
    return jsonify({'authenticated': False}), 401


@auth.route('/profile', methods=['PUT'])
def update_profile():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    user_id = session['user_id']
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    data = request.get_json()
    user.firstName = data.get('firstName', user.firstName)
    middleNames = data.get('middleNames', '').strip()
    user.lastName = data.get('lastName', user.lastName)
    user.email = data.get('email', user.email)
    user.gender = data.get('gender', user.gender)
    user.date_of_birth = data.get('date_of_birth', user.date_of_birth)
    company = data.get('company', user.company)
    job_title = data.get('job_title', user.job_title)
    profile_photo = request.files.get('profile_photo')

    if middleNames:
        user.middleNames = middleNames
    else:
        None
    if company:
        user.company = company
    if job_title:
        user.job_title = job_title
    if profile_photo and allowed_file(profile_photo.filename):
        filename = secure_filename(profile_photo.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        profile_photo.save(filepath)
        user.profile_photo = filename

    db.session.commit()
    return jsonify({'message': 'Profile updated successfully'})

@auth.route('/profile/photo', methods=['DELETE'])
def delete_profile_photo():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"error": "Unauthorized"}), 401

    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    if user.profile_photo:
        photo_path = os.path.join(UPLOAD_FOLDER, user.profile_photo)
        if os.path.exists(photo_path):
            os.remove(photo_path)
        user.profile_photo = None
        db.session.commit()
        return jsonify({"message": "Profile photo deleted successfully"})

    return jsonify({"error": "No profile photo to delete"}), 400


@auth.route('/update-password', methods=['PUT'])
def update_password():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    user_id = session['user_id']
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    data = request.get_json()
    current_password = data.get('currentPassword')
    new_password = data.get('newPassword')

    if not bcrypt.check_password_hash(user.password, current_password):
        return jsonify({'error': 'Current password is incorrect'}), 400

    user.password = bcrypt.generate_password_hash(new_password).decode('utf-8')
    db.session.commit()
    return jsonify({'message': 'Password updated successfully'})

