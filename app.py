from flask import Flask, request, redirect, send_from_directory, render_template_string, jsonify, session
from pymongo import MongoClient
from bson import ObjectId
from flask_bcrypt import Bcrypt
from datetime import datetime
import os
from werkzeug.utils import secure_filename

app = Flask(__name__, static_folder='public', template_folder='templates')
app.secret_key = 'your_secret_key'

# MongoDB setup
client = MongoClient('mongodb://localhost:27017/')
db = client['church_db']
admins_collection = db['admins']
events_collection = db['events']
feedback_collection = db['feedback']
admin_logs_collection = db['admin_logs']
bcrypt = Bcrypt(app)

# --- ADMIN AUTHENTICATION USING MONGODB ---
@app.route('/admin-login')
def admin_login():
    return render_template('admin-login.html')

@app.route('/admin-dashboard', methods=['POST', 'GET'])
def admin_dashboard():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        admin = admins_collection.find_one({"username": username})
        if admin and bcrypt.check_password_hash(admin['password'], password):
            session['admin_logged_in'] = True
            session['admin_username'] = username
            return render_template('admin-dashboard.html')
        else:
            return "Invalid credentials. Please go back and try again.", 401
    else:
        if session.get('admin_logged_in'):
            return render_template('admin-dashboard.html')
        else:
            return redirect('/admin-login')

@app.route('/admin-logout')
def admin_logout():
    session.clear()
    return redirect('/admin-login')

# --- ADMIN MANAGEMENT ROUTES ---
@app.route('/admin-list')
def admin_list():
    # View all registered admins (for demonstration, not secure for production)
    if not session.get('admin_logged_in'):
        return redirect('/admin-login')
    admins = list(admins_collection.find({}, {"password": 0}))  # Hide password hash
    for admin in admins:
        admin['_id'] = str(admin['_id'])
    return jsonify(admins)

@app.route('/admin-logs')
def admin_logs():
    # View admin action logs
    if not session.get('admin_logged_in'):
        return redirect('/admin-login')
    logs = list(admin_logs_collection.find().sort("timestamp", -1))
    for log in logs:
        log['_id'] = str(log['_id'])
        log['timestamp'] = log['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
    return jsonify(logs)

# --- FEEDBACK ROUTES ---
@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    data = request.json
    feedback_collection.insert_one({
        "name": data.get("name", ""),
        "message": data.get("message", ""),
        "timestamp": datetime.utcnow()
    })
    return jsonify({"message": "Feedback submitted!"}), 201

@app.route('/api/feedback', methods=['GET'])
def get_feedback():
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    feedbacks = []
    for fb in feedback_collection.find().sort("timestamp", -1):
        feedbacks.append({
            "_id": str(fb["_id"]),
            "name": fb.get("name", ""),
            "message": fb.get("message", ""),
            "timestamp": fb["timestamp"].strftime('%Y-%m-%d %H:%M:%S')
        })
    return jsonify(feedbacks)

# --- EVENTS API ENDPOINTS WITH LOGGING ---
@app.route('/api/events', methods=['GET'])
def get_events():
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    events = []
    for event in db.events.find():
        events.append({
            "_id": str(event["_id"]),
            "title": event.get("title", ""),
            "date": event.get("date", ""),
            "description": event.get("description", ""),
            "image": event.get("image", "")
        })
    return jsonify(events)

@app.route('/api/events/<event_id>', methods=['PUT'])
def update_event(event_id):
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json
    events_collection.update_one(
        {"_id": ObjectId(event_id)},
        {"$set": {
            "title": data["title"],
            "date": data["date"],
            "description": data["description"]
        }}
    )
    # Log admin action
    admin_logs_collection.insert_one({
        "admin": session.get('admin_username', 'unknown'),
        "action": "update_event",
        "event_id": event_id,
        "details": data,
        "timestamp": datetime.utcnow()
    })
    return jsonify({"message": "Event updated successfully!"})

# --- STATIC AND PAGE ROUTES (unchanged) ---
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/services')
def services():
    services = list(db.services.find())
    for s in services:
        s['_id'] = str(s['_id'])
    return render_template('services.html', services=services)

@app.route('/ministries')
def ministries():
    ministries = list(db.ministries.find())
    for ministry in ministries:
        ministry['_id'] = str(ministry['_id'])
    return render_template('ministries.html', ministries=ministries)

@app.route('/praise-and-worship.html')
def praise_and_worship():
    return render_template('praise-and-worship.html')

@app.route('/youth.html')
def youth():
    return render_template('youth.html')

@app.route('/ushering.html')
def ushering():
    return render_template('ushering.html')

@app.route('/children.html')
def children():
    return render_template('children.html')

@app.route('/media.html')
def media():
    return render_template('media.html')

@app.route('/discipleship.html')
def discipleship():
    return render_template('discipleship.html')

@app.route('/intercessory.html')
def intercessory():
    return render_template('intercessory.html')

@app.route('/guidance-and-counseling.html')
def guidance_and_counseling():
    return render_template('guidance-and-counseling.html')

@app.route('/mission.html')
def mission():
    return render_template('mission.html')

@app.route('/men.html')
def men():
    return render_template('men.html')

@app.route('/women.html')
def women():
    return render_template('women.html')

@app.route('/offering')
def offering():
    return render_template('offering.html')

from flask import render_template

@app.route('/events')
def events():
    events = list(events_collection.find())
    for event in events:
        event['_id'] = str(event['_id'])
    return render_template('events.html', events=events)

@app.route('/gallery')
def gallery():
    images = list(db.gallery.find())
    for img in images:
        img['url'] = '/gallery_images/' + img['filename']
    return render_template('gallery.html', images=images)

@app.route('/feedback')
def feedback():
    return render_template('feedback.html')

@app.route('/assets/<path:filename>')
def assets(filename):
    return send_from_directory('public/assets', filename)

@app.route('/admin-edit-feedback')
def admin_edit_feedback():
    if not session.get('admin_logged_in'):
        return redirect('/admin-login')
    return render_template('admin-edit-feedback.html')


@app.route('/admin-edit-events')
def admin_edit_events():
    if not session.get('admin_logged_in'):
        return redirect('/admin-login')
    return render_template('admin-edit-events.html')

@app.route('/admin-edit-gallery')
def admin_edit_gallery():
    if not session.get('admin_logged_in'):
        return redirect('/admin-login')
    return render_template('admin-edit-gallery.html')

@app.route('/admin-edit-ministries')
def admin_edit_ministries():
    if not session.get('admin_logged_in'):
        return redirect('/admin-login')
    return render_template('admin-edit-ministries.html')

import os
from werkzeug.utils import secure_filename

# Allowed extensions for images
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

import os

@app.route('/api/gallery/upload', methods=['POST'])
def upload_gallery_image():
    print("Upload endpoint hit")
    if not session.get('admin_logged_in'):
        print("Not logged in")
        return jsonify({"error": "Unauthorized"}), 401
    if 'image' not in request.files:
        print("No file part")
        return jsonify({"error": "No file part"}), 400
    file = request.files['image']
    print("File received:", file.filename)
    if file.filename == '':
        print("No selected file")
        return jsonify({"error": "No selected file"}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Use absolute path for saving
        save_dir = os.path.join(app.root_path, 'public', 'gallery_images')
        os.makedirs(save_dir, exist_ok=True)
        save_path = os.path.join(save_dir, filename)
        print("Saving to:", save_path)
        file.save(save_path)
        db.gallery.insert_one({'filename': filename})
        print("Upload successful")
        return jsonify({"message": "Image uploaded successfully!"}), 201
    print("Invalid file type")
    return jsonify({"error": "Invalid file type"}), 400

@app.route('/gallery_images/<path:filename>')
def gallery_images(filename):
    return send_from_directory('public/gallery_images', filename)

@app.route('/api/events', methods=['POST'])
def add_event():
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    title = request.form.get('title')
    date = request.form.get('date')
    description = request.form.get('description')
    image = request.files.get('image')
    image_filename = None
    if image and allowed_file(image.filename):
        image_filename = secure_filename(image.filename)
        save_dir = os.path.join(app.root_path, 'public', 'event_images')
        os.makedirs(save_dir, exist_ok=True)
        image.save(os.path.join(save_dir, image_filename))
    event = {
        "title": title,
        "date": date,
        "description": description,
        "image": image_filename
    }
    db.events.insert_one(event)
    return jsonify({"message": "Event added successfully!"}), 201

@app.route('/api/events/<event_id>', methods=['DELETE'])
def delete_event(event_id):
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    db.events.delete_one({"_id": ObjectId(event_id)})
    return jsonify({"message": "Event deleted."})

@app.route('/event_images/<path:filename>')
def event_images(filename):
    return send_from_directory('public/event_images', filename)

@app.route('/api/gallery/<filename>', methods=['DELETE'])
def delete_gallery_image(filename):
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    # Remove from DB
    db.gallery.delete_one({'filename': filename})
    # Remove file from disk
    import os
    file_path = os.path.join(app.root_path, 'public', 'gallery_images', filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    return jsonify({"message": "Image deleted successfully!"})

@app.route('/api/gallery', methods=['GET'])
def get_gallery():
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    images = []
    for img in db.gallery.find():
        images.append({'filename': img['filename']})
    return jsonify(images)

from flask import request, jsonify
from bson import ObjectId

@app.route('/api/ministries', methods=['GET'])
def get_ministries():
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    ministries = []
    for m in db.ministries.find():
        m['_id'] = str(m['_id'])
        ministries.append(m)
    return jsonify(ministries)

@app.route('/api/ministries/<ministry_id>', methods=['GET'])
def get_ministry(ministry_id):
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    m = db.ministries.find_one({"_id": ObjectId(ministry_id)})
    if not m:
        return jsonify({"error": "Not found"}), 404
    m['_id'] = str(m['_id'])
    return jsonify(m)

@app.route('/api/ministries', methods=['POST'])
def add_ministry():
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json
    ministry = {
        "name": data.get("name", ""),
        "description": data.get("description", ""),
        "theme": data.get("theme", ""),
        "projects": data.get("projects", []),
        "photos": data.get("photos", []),
        "announcements": data.get("announcements", [])
    }
    result = db.ministries.insert_one(ministry)
    ministry['_id'] = str(result.inserted_id)
    return jsonify(ministry), 201

@app.route('/api/ministries/<ministry_id>', methods=['PUT'])
def update_ministry(ministry_id):
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json
    db.ministries.update_one(
        {"_id": ObjectId(ministry_id)},
        {"$set": data}
    )
    return jsonify({"message": "Ministry updated."})

@app.route('/api/ministries/<ministry_id>', methods=['DELETE'])
def delete_ministry(ministry_id):
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    db.ministries.delete_one({"_id": ObjectId(ministry_id)})
    return jsonify({"message": "Ministry deleted."})

# Photo upload for ministries
@app.route('/api/ministries/<ministry_id>/photos', methods=['POST'])
def upload_ministry_photo(ministry_id):
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    if 'photo' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['photo']
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        save_dir = os.path.join(app.root_path, 'public', 'ministry_photos')
        os.makedirs(save_dir, exist_ok=True)
        file.save(os.path.join(save_dir, filename))
        db.ministries.update_one(
            {"_id": ObjectId(ministry_id)},
            {"$push": {"photos": filename}}
        )
        return jsonify({"message": "Photo uploaded.", "filename": filename}), 201
    return jsonify({"error": "Invalid file type"}), 400

@app.route('/api/ministries/<ministry_id>/photos/<filename>', methods=['DELETE'])
def delete_ministry_photo(ministry_id, filename):
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    db.ministries.update_one(
        {"_id": ObjectId(ministry_id)},
        {"$pull": {"photos": filename}}
    )
    file_path = os.path.join(app.root_path, 'public', 'ministry_photos', filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    return jsonify({"message": "Photo deleted."})

@app.route('/ministry_photos/<path:filename>')
def ministry_photos(filename):
    return send_from_directory('public/ministry_photos', filename)

# --- CHURCH SERVICES API ---

@app.route('/api/services', methods=['GET'])
def get_services():
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    services = []
    for s in db.services.find():
        s['_id'] = str(s['_id'])
        services.append(s)
    return jsonify(services)

@app.route('/api/services', methods=['POST'])
def add_service():
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    data = request.json
    service = {
        "title": data.get("title", ""),
        "description": data.get("description", ""),
        "date": data.get("date", ""),
        "time": data.get("time", ""),
        "venue": data.get("venue", "")
    }
    result = db.services.insert_one(service)
    service['_id'] = str(result.inserted_id)
    return jsonify(service), 201

@app.route('/api/services/<service_id>', methods=['DELETE'])
def delete_service(service_id):
    if not session.get('admin_logged_in'):
        return jsonify({"error": "Unauthorized"}), 401
    db.services.delete_one({"_id": ObjectId(service_id)})
    return jsonify({"message": "Service deleted."})

@app.route('/admin-edit-services')
def admin_edit_services():
    if not session.get('admin_logged_in'):
        return redirect('/admin-login')
    return render_template('admin-edit-services.html')


@app.route('/ministries/<ministry_id>')
def ministry_detail(ministry_id):
    ministry = db.ministries.find_one({"_id": ObjectId(ministry_id)})
    if not ministry:
        return "Ministry not found", 404
    ministry['_id'] = str(ministry['_id'])
    return render_template('ministry_detail.html', ministry=ministry)


if __name__ == '__main__':
    app.run(debug=True)