from flask import Flask, request
from flask_socketio import SocketIO
from flask_socketio import join_room, leave_room
import json
import os
import threading

import utilities
import discord_bot

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'secret!')
sio = SocketIO(app)
client = discord_bot.testing()


@app.route("/")
def index():
    return "Server is up and running!"


@app.route("/push", methods=['GET', 'POST'])
def push():
    """Route to create a room."""
    data = request.values.to_dict()
    utilities.create_room(data)
    return json.dumps({"status": "1"})


@app.route("/display", methods=['GET', 'POST'])
def display():
    """Route to return JSON value of all the rooms."""
    rooms = utilities.get_rooms()
    return json.dumps({"rooms": rooms})


@app.route("/connections", methods=["GET", "POST"])
def connections():
    """Route to return count of all connections to a room."""
    target = request.values.get("room")
    conns = utilities.num_connections(target)
    return json.dumps({"connections": conns})


@app.route("/count", methods=["GET", "POST"])
def count():
    """Route to return count of all rooms."""
    room_count = utilities.count_rooms()
    return json.dumps({"count": room_count})


@app.route("/leave", methods=["GET", "POST"])
def leave():
    params = request.values.to_dict()
    utilities.leave_room("id", params["id"])
    return json.dumps({"status": "1"})


@sio.on('json')
def handle_json(message):
    """Gets a message in JSON format."""
    data = json.loads(message)
    room = data["room"]
    sio.send(message, to=room)


@sio.on("join")
def on_join(data):
    """Handle someone joining a room."""
    room = data["room"]
    join_room(room)


@sio.on("leave")
def on_leave(data):
    """Handle someone leaving a room."""
    leave_room(data["room"])
    utilities.leave_room("id", data["value"])


@sio.on('connect')
def test_connect(auth):
    print("Client connected to the server!")


def run_server():
    sio.run(app, port=3000)


if __name__ == '__main__':
    server_thread = threading.Thread(target=run_server)
    server_thread.start()
    client.run(os.getenv("BOT_TOKEN"))
