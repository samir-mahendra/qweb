import time

from flask import Flask, send_file

app = Flask(__name__)


@app.route("/")
def main():
    return send_file("xhr_chain.html")


@app.route("/step/<int:n>")
def step(n):
    # one of the page's requests while it builds; each takes a moment
    time.sleep(0.1)
    return str(n)


@app.route("/ping")
def ping():
    return "ok"
