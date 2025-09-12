from flask import Flask, request, render_template, flash, redirect, url_for, session, get_flashed_messages
import os
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS

app = Flask(__name__)
app.secret_key = 'supersecretkey'
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# --- Extract GPS Data from Uploaded Image ---
def get_photo_location(filepath):
    try:
        image = Image.open(filepath)
        exif_data = image._getexif()
        if not exif_data:
            return None, None

        gps_data = {}
        for tag, value in exif_data.items():
            if TAGS.get(tag) == 'GPSInfo':
                for gps_tag, gps_value in value.items():
                    gps_data[GPSTAGS.get(gps_tag)] = gps_value

        def convert_to_degrees(value):
            d, m, s = value
            return float(d) + (float(m) / 60.0) + (float(s) / 3600.0)

        if 'GPSLatitude' in gps_data and 'GPSLongitude' in gps_data:
            lat = convert_to_degrees(gps_data['GPSLatitude'])
            lon = convert_to_degrees(gps_data['GPSLongitude'])

            if gps_data.get('GPSLatitudeRef') == 'S':
                lat = -lat
            if gps_data.get('GPSLongitudeRef') == 'W':
                lon = -lon

            return lat, lon
        return None, None
    except Exception as e:
        print(f"EXIF read error: {e}")
        return None, None

# --- Routes ---
@app.route('/')
def index():
    # Clear old flash messages
    _ = get_flashed_messages()

    photo_lat = session.get('photo_lat')
    photo_lng = session.get('photo_lng')
    return render_template('index.html', photo_lat=photo_lat, photo_lng=photo_lng)

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    photo_lat, photo_lng = get_photo_location(filepath)

    if photo_lat is not None and photo_lng is not None:
        session['photo_lat'] = photo_lat
        session['photo_lng'] = photo_lng
        flash('Photo uploaded successfully. Location extracted.', 'info')
    else:
        session.pop('photo_lat', None)
        session.pop('photo_lng', None)
        flash('No GPS data found in photo. Please manually select location on map.', 'warning')

    return redirect(url_for('index'))

@app.route('/confirm', methods=['POST'])
def confirm():
    map_lat = float(request.form['map_lat'])
    map_lng = float(request.form['map_lng'])

    session['confirmed_lat'] = map_lat
    session['confirmed_lng'] = map_lng

    return redirect(url_for('confirmation'))

@app.route('/confirmation')
def confirmation():
    lat = session.pop('confirmed_lat', None)
    lng = session.pop('confirmed_lng', None)

    return render_template('confirmation.html', lat=lat, lng=lng)

if __name__ == '__main__':
    app.run(debug=True)
