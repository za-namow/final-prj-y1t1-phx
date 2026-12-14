"""Student unittests for the ENIGMAAAAAAAAA."""

import unittest

from enigma import (
    ALPHABET,
    REFLECTOR_B,
    ROTOR_SPECS,
    EnigmaMachine,
    Rotor,
    Plugboard,
    Reflector,
    make_machine,
)


class TestEnigmaStudent(unittest.TestCase):


    def test_01_plugboard_invalid_pairs(self):
        with self.assertRaises(ValueError):
            Plugboard(("AA",))

        with self.assertRaises(ValueError):
            Plugboard(("AB", "BC"))



    def test_02_plugboard_lowercase_and_sorting(self):
        board = Plugboard(("dc", "ba"))
        self.assertEqual(board.pairs, ("AB", "CD"))
        self.assertEqual(board.swap(0), 1)  # A -> B
        self.assertEqual(board.swap(3), 2)  # D -> C



    def test_03_rotor_invalid_position(self):
        wiring, notch = ROTOR_SPECS["I"]
        rotor = Rotor("I", wiring, notch, position="A")
        with self.assertRaises(ValueError):
            rotor.position = "5"



    def test_04_reflector_invalid_wiring(self):
        with self.assertRaises(ValueError):
            Reflector(ALPHABET)



    def test_05_machine_duplicate_rotors(self):
        wiring_1, notch_1 = ROTOR_SPECS["I"]
        wiring_2, notch_2 = ROTOR_SPECS["II"]

        rotor_l = Rotor("I", wiring_1, notch_1)
        rotor_m = Rotor("I", wiring_1, notch_1)
        rotor_r = Rotor("II", wiring_2, notch_2)

        reflect = Reflector(REFLECTOR_B)
        p = Plugboard()

        with self.assertRaises(ValueError):
            EnigmaMachine(rotor_l, rotor_m, rotor_r, reflect, p)



    def test_06_set_positions_invalid_input(self):
        machine = make_machine(positions="ADU")
        with self.assertRaises(ValueError):
            machine.set_positions("A?C")
        self.assertEqual(machine.positions, "ADU")



    def test_07_ignore_punctuation_and_keep_state(self):
        machine = make_machine(positions="AAA")
        result1 = machine.process_text("123 !@#")
        self.assertEqual(result1, "")
        self.assertEqual(machine.positions, "AAA")
        part1 = machine.process_text("HELLO ")
        part2 = machine.process_text("WORLD!")
        self.assertEqual(part1 + part2, "ILBDAAMTAZ")



    def test_08_custom_order_round_trip(self):
        """Custom rotor order and plugboard pairs encrypt and decrypt back."""
        send = make_machine(positions="MCK", pairs=("AB", "CD"), order=("III", "II", "I"))
        text = send.process_text("PYTHON")

        receive = make_machine(positions="MCK", pairs=("AB", "CD"), order=("III", "II", "I"))
        decrypt = receive.process_text(text)

        self.assertEqual(decrypt, "PYTHON")


if __name__ == "__main__":
    unittest.main()