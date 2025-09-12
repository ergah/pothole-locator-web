# pothole-locator-web
Everett Pothole locator via geolocation from photos
git clone https://github.com/ergah/pothole-locator-web.git
cd pothole-locator-web
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py   # then open http://127.0.0.1:5000

git clone https://github.com/ergah/pothole-locator-web.git
cd pothole-locator-web
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py app.py   # open http://127.0.0.1:5000

flask run --host=0.0.0.0 --port=5000
# or in app.py: app.run(host="0.0.0.0", port=5000, debug=True)
