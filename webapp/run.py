"""Start the comparison app without reading or writing the original SQLite cache."""
import os
from pathlib import Path


def main():
    # DATABASE_PATH is read when lemon.database is first imported. Set it before
    # importing the adapter, in this process only. Ignore inherited baseline paths.
    runtime = Path(__file__).resolve().parent / '.runtime'
    runtime.mkdir(exist_ok=True)
    os.environ['DATABASE_PATH'] = str(runtime / 'webapp.db')
    from .server import app
    app.run(host='127.0.0.1', port=5001)


if __name__ == '__main__':
    main()
