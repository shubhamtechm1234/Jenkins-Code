from flask import Flask, jsonify
import os, socket

app = Flask(__name__)
VERSION = os.getenv("APP_VERSION", "1.0")

@app.get("/")
def home():
    return f'''<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Jenkins CI/CD Demo</title><style>
    body {{font-family:Arial;background:#101827;color:#f8fafc;display:grid;place-items:center;min-height:100vh;margin:0}}
    main {{max-width:650px;margin:24px;padding:36px;border-radius:18px;background:#1e293b}}
    h1 {{color:#38bdf8}} code {{color:#86efac}}</style></head><body><main>
    <h1>Application deployed successfully,Thanks for watching !</h1>
    <h1> Please Subscribe this Channel !</h1>
    <p>Built with Jenkins, packaged with Docker, deployed on AWS EC2.</p>
    <p>App version: <code>{VERSION}</code></p>
    <p>Container hostname: <code>{socket.gethostname()}</code></p>
    <p>Health check: <code>/health</code></p></main></body></html>'''

@app.get("/health")
def health():
    return jsonify(status="ok", version=VERSION), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
