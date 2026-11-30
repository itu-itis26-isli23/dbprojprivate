"""Start the ABROAD Flask demo.

Run from the repository root after scripts/init_db.py has loaded MySQL.
"""

from app import create_app

app = create_app()


if __name__ == "__main__":
    # Local meeting demo only. debug reloads the process when a file changes.
    app.run(host="127.0.0.1", port=5000, debug=True)
