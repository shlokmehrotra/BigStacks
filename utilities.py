import firebase_admin
from firebase_admin import credentials
from firebase_admin import db
import os


def load_config():
    """Load config from config.txt and set environment variables."""
    with open("config.txt", "r") as f:
        config = [line.strip() for line in f]

    os.environ["BOT_TOKEN"] = str(config[0].split("=")[1])
    os.environ["FB_CRED"] = str(config[1].split("=")[1])
    os.environ["FB_DB_URL"] = str(config[2].split("=")[1])


load_config()

cred = credentials.Certificate(os.getenv("FB_CRED"))

firebase_admin.initialize_app(cred, {
    'databaseURL': os.getenv("FB_DB_URL")
})

ref = db.reference('/channels')


def room_exists(target):
    """Check if a room exists within the firebase."""
    values = db.reference('/channels').get()
    return values and target in values


def get_rooms():
    """Display all the active rooms."""
    values = db.reference('/channels').get()
    return values if values else []


def count_rooms():
    """Return the amount of rooms."""
    values = db.reference('/channels').get()
    if not values:
        return 0
    return len(values)


def create_room(data):
    """Create a room in DB."""
    join_room(data)


def join_room(params):
    """Add a room object to DB."""
    channel_ = ref.child(params.get("room"))
    channel_.push(params)


def delete_room(name):
    """Delete a room from DB."""
    ref.child(name).delete()


def leave_room(key, value):
    """Leave a room. key is the name of the field, value is its value."""
    values = ref.get()
    room = find_room(key, value)
    if not room:
        return
    for i, data in values[room].items():
        if data[key] == value:
            values[room].pop(i)
            ref.set(values)
            break

    if num_connections(room) == 0:
        delete_room(room)


def find_room(key, value):
    """Return a room name, given a key and value to look for."""
    values = ref.get()
    if not values:
        return None
    for room_name, room_data in values.items():
        for _, data in room_data.items():
            if key in data and value == str(data[key]):
                return room_name
    return None


def num_connections(room):
    """Return number of connections in a room."""
    values = db.reference('/channels').get()
    if not values or room not in values:
        return 0
    return len(values[room])
