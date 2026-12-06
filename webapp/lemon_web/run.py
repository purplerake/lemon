"""Local development launcher. Database and credentials are scoped to this project."""
from .server import app

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001)
