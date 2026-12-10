import time

from flask import Flask, send_file

app = Flask(__name__)


@app.route("/")
def main():
    return send_file("xhr_click.html")


@app.route("/list")
def list_b():
    time.sleep(1)
    return "List B"


@app.route("/ping")
def ping():
    return "ok"
