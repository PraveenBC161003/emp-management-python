from src.app import create_app

app = create_app() # Here app becomes Full backend application

if __name__ == "__main__":
    # Flask development server starts here
    app.run( # Starts the HTTP server, requests listener and this is the Flask runtime loop
        
        debug=app.config["DEBUG"], # Without debug -> Changing the code restarts manually. With debug, By saving the file, Flask restarts automatically
        # Feature: Auto reload - Server restarts on code change
        # Feature: Detailed error page - Shows traceback
        # Faster development - No manual restart

        port=app.config["PORT"] # Tells the Flask on which port to run on
    )
