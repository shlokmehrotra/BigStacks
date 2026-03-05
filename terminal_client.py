import socketio
import json
import requests
from uuid import uuid4


def show_help():
    print('''
    ------- HELP ------
    $create: Create a room.
    $display: Display all active rooms.
    $help: Shows the default help message (this one).
    $join: Join a channel.
    $leave: Leave a particular channel.
    $count: Return the number of rooms.
    $status: Displays current status.
    ''')


def get_user():
    """Get user as a string input."""
    temp = input("Enter an alias: ")

    while not temp or " " in temp:
        if not temp:
            temp = input("User can't be blank! Please try again: ")
        else:
            temp = input("Username can't have spaces! Please try again: ")

    return temp


def get_room():
    """Get room to join as a string input."""
    temp = input("Enter a room to talk in: ")

    while not temp or " " in temp:
        if not temp:
            temp = input("Room can't be blank! Please try again: ")
        else:
            temp = input("Room name can't have spaces! Please try again: ")

    return temp


show_help()
user = get_user()
room = get_room()
uuid = str(uuid4())

URL = "http://127.0.0.1:3000"
sio = socketio.Client()


def create(room_name):
    params = {"user": user, "room": room_name, "id": uuid}
    requests.get(f"{URL}/push", params)
    sio.emit("join", params)


def display():
    r = requests.get(f"{URL}/display", {})
    result = r.json()
    rooms = result["rooms"]

    if not rooms:
        print("----- NO ACTIVE ROOMS ----")
        return
    print("----- ACTIVE ROOMS ----")
    print("\t- ", end="")
    print("\n\t- ".join(rooms))


def join(room_name):
    params = {"user": user, "room": room_name, "id": uuid}
    requests.get(f"{URL}/push", params)
    sio.emit("join", params)


def leave():
    global room
    params = {"key": "id", "value": uuid, "room": room}
    sio.emit("leave", params)
    room = None


def count():
    r = requests.get(f"{URL}/count", {})
    result = r.json()
    print(result["count"])


def status():
    if room:
        print(f"Currently connected to {room}")
    else:
        print("Not part of a room!")


@sio.event
def message(message):
    data = json.loads(message)
    if data["id"] != uuid:
        print(f"\r{data['user']}: {data['msg']}")


@sio.event
def connect():
    print("Connected to the server, type to send messages!")


@sio.event
def connect_error(data):
    print("Connection Error!")


@sio.event
def disconnect():
    print("Disconnected!")


commands = {
    "create": create,
    "display": display,
    "help": show_help,
    "join": join,
    "leave": leave,
    "count": count,
    "status": status,
}

sio.connect(URL)
create(room)

while True:
    message_text = input()
    command = None

    for c in commands:
        if message_text.lower().startswith("$" + c):
            command = c
            break

    if command is not None:
        arguments = message_text.split()

        if command in ("join", "create"):
            if len(arguments) < 2:
                print("Please name your room. Retype the command and try again.")
                continue
            leave()
            room = arguments[1]
            commands[command](arguments[1])
        else:
            commands[command]()
    else:
        data = {"user": user, "msg": message_text, "room": room, "id": uuid}
        message_data = json.dumps(data)
        sio.emit("json", message_data)
