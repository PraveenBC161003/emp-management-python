# This is the Central Application Boot strapper or Main Backend assembly layer, It's responsibility is Building and writing the complete Flask microservice together 

from flask import Flask, jsonify # jsonify - Converts Python dict into JSON response

# Config imports - application settings [ DEBUG, PORT, MONGO_URI, REDIS_HOST, APP_NAME ]
from src.config.settings import Config
from src.config.mongo import setup_indexes    # Imports MongoDB index setup function - email index, employeeCode index, department index
from src.config.redis_client import get_redis # Imports Redis connection initializer, Creates Redis cache connection

# Routes import
from src.api.v1.employees.routes import employee_bp # This imports employee blueprint = API module grouping
from src.api.v1.groups.routes import group_bp       # This imports Group APIs

# This file is the "Central Application Bootstrap" - It builds the entire Flask microservice. Every major backend system component gets connected here.

def create_app():                  # This is the Application Factory Function, Very important enterprise pattern
    app = Flask(__name__)          # Creates Flask application object. Actual backend application
    app.config.from_object(Config) # This loads all the settings from Config

    # Setup MongoDB indexes
    try:
        setup_indexes()
        print("✅ MongoDB indexes created")
    except Exception as e:
        print(f"⚠️  MongoDB index setup failed: {e}") # During startup, The backend creates MongoDB indexes automatically. By this, manually created indexes can be avoided

    # Initialise Redis connection - During startup, because to ensure Redis is reachable and working before APIs start serving
    get_redis()

    # Register blueprints - Connects APIs to Flask 
    app.register_blueprint(employee_bp)
    app.register_blueprint(group_bp)

    # Health check
    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({"status": "OK", "app": app.config.get("APP_NAME")}), 200

    @app.route("/", methods=["GET"])
    def home():
        return jsonify({
            "message": "Employee Management Microservice Running",
            "app_name": app.config.get("APP_NAME"),
            "version": "v1",
        }), 200

    # Global error handlers
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"success": False, "message": "Route not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"success": False, "message": "Method not allowed"}), 405

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"success": False, "message": "Internal server error"}), 500

    return app
