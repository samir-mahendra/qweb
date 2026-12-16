import time

from flask import Flask, send_file

app = Flask(__name__)


@app.route("/")
def main():
    return send_file("xhr_load.html")


@app.route("/defaults")
def defaults():
    # the page asks for this while it loads; the answer comes after the load event
    time.sleep(1.5)
    return "Pat"


@app.route("/ping")
def ping():
    return "ok"
