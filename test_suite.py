import unittest
import utilities


class TestRoomMethods(unittest.TestCase):

    def test_room_create(self):
        utilities.delete_room("Howdy1")

        rooms_before = utilities.count_rooms()
        utilities.create_room({"room": "Howdy1"})
        rooms_after = utilities.count_rooms()
        utilities.delete_room("Howdy1")
        self.assertEqual(rooms_before + 1, rooms_after)

    def test_room_delete(self):
        utilities.delete_room("Howdy2")

        utilities.create_room({"room": "Howdy2"})
        rooms_before = utilities.count_rooms()
        utilities.delete_room("Howdy2")
        rooms_after = utilities.count_rooms()
        self.assertEqual(rooms_before - 1, rooms_after)

    def test_create_multiple_rooms(self):
        room_names = ["Yabba", "Dabba", "Doo", "Badoo"]
        for name in room_names:
            utilities.delete_room(name)

        rooms_before = utilities.count_rooms()
        for name in room_names:
            utilities.create_room({"room": name})
        rooms_after = utilities.count_rooms()

        for name in room_names:
            utilities.delete_room(name)

        self.assertEqual(rooms_before + 4, rooms_after)


if __name__ == '__main__':
    unittest.main()
