from flask import Flask
from flask_session import Session
from flask_cors import CORS
from flask_migrate import Migrate
from config import Config
from models import db, bcrypt
from routes import auth

app = Flask(__name__)
app.config.from_object(Config)
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SECRET_KEY'] = 'your_secret_key'

db.init_app(app)
bcrypt.init_app(app)
CORS(app, supports_credentials=True)
Session(app)
migrate = Migrate(app, db)

app.register_blueprint(auth, url_prefix='/api/auth')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

