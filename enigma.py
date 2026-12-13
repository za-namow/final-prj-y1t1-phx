"""Student starter: simplified three-rotor Enigma I simulator.

All rotor ring settings are fixed at A. Implement TODOs 1-8; do not add
ring-setting controls. Only Python 3.10+ and its standard library are needed.

How to use the examples in these docstrings
--------------------------------------------
A line beginning with ``>>>`` is a *doctest*: an example of what the completed
code should do. It is a specification and a small executable test, not a hint
that reveals the implementation. For example, ``swap(0) == 1`` means that an
input A (index 0) is connected to B (index 1).

After completing TODOs, run the examples with:

    python -m doctest -v enigma_starter_simplified.py

Run the more thorough public tests with:

    python -m unittest -v test_enigma_public_simplified.py

IMPORTANT: The doctests for unimplemented TODOs will FAIL at first. That is
expected! Work through TODOs progressively, rerunning doctest as you go.
"""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ROTOR_SPECS = {
    "I": ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
    "II": ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
}
REFLECTOR_B = "YRUHQSLDPXNGOKMIEBFZCWVJAT"


def _index(letter):
    """Return the zero-based index of one uppercase letter A-Z.

    Args:
        letter: Exactly one uppercase ASCII letter, such as ``"C"``.

    Returns:
        An integer from 0 (A) through 25 (Z).

    Raises:
        ValueError: If the argument is not exactly one uppercase A-Z letter.

    Examples (provided implementation: these should pass immediately):
        >>> _index("A")
        0
        >>> _index("Z")
        25
        >>> _index("a")
        Traceback (most recent call last):
        ...
        ValueError: Expected one uppercase letter A-Z
    """
    if not isinstance(letter, str) or len(letter) != 1 or letter not in ALPHABET:
        raise ValueError("Expected one uppercase letter A-Z")
    return ord(letter) - ord("A")


def _permutation(wiring):
    """Validate a wiring string and convert it to a permutation of 0..25.

    The character at index 0 tells us where input A is connected, and so on.
    A valid rotor wiring contains every letter A-Z *exactly once*.

    Args:
        wiring: A 26-character permutation of uppercase A-Z.

    Returns:
        An immutable tuple of 26 zero-based output indices.

    Raises:
        ValueError: If any letter is missing, repeated, or invalid.

    Examples (provided implementation):
        >>> _permutation(ALPHABET)[:4]
        (0, 1, 2, 3)
        >>> _permutation(ROTOR_SPECS["I"][0])[:3]
        (4, 10, 12)
        >>> _permutation("A" * 26)
        Traceback (most recent call last):
        ...
        ValueError: Wiring must be a permutation of A-Z
    """
    if not isinstance(wiring, str) or len(wiring) != 26 or set(wiring) != set(ALPHABET):
        raise ValueError("Wiring must be a permutation of A-Z")
    return tuple(_index(letter) for letter in wiring)


class Plugboard:
    """Optional swaps at both ends of the Enigma electrical signal path.

    Each letter can appear in at most one pair. Unpaired letters map to
    themselves. ``swap`` accepts indices 0..25 rather than letters.

    The plugboard is *reciprocal*: if A swaps with B, B swaps with A.
    """

    def __init__(self, pairs=()):
        """Configure up to 10 nonoverlapping, unordered letter pairs.

        Args:
            pairs: Iterable of two-letter strings, e.g. ``("AB", "CD")``.
                   Treat pairs case-insensitively; normalize them to A-Z.

        Raises:
            ValueError: If a pair is malformed, repeats a letter, connects
                        a letter to itself, or exceeds the 10-pair limit.

        Examples (complete TODO 1 to make these pass):
            >>> board = Plugboard(("ba", "dc"))
            >>> board.pairs
            ('AB', 'CD')
            >>> Plugboard(("AB", "BC"))
            Traceback (most recent call last):
            ...
            ValueError: Plugboard letters must be distinct and unused
        """
        pair_list = list(pairs)
        if len(pair_list) > 10:
            raise ValueError("Buddy, plugboard supports 10 pairs max")

        used = set()
        mapping = list(range(26))
        normalized_pairs = []

        for pair in pair_list:
            if not isinstance(pair, str) or len(pair) != 2:
                raise ValueError("Each pair of plugboard must be formatted into 2-letter string")


            a, b = pair.upper()
            idx_a = _index(a)
            idx_b = _index(b)

            if idx_a == idx_b or idx_a in used or idx_b in used:
                raise ValueError("Plugboard letters must be distinct and unused")


            used.add(idx_a)
            used.add(idx_b)
            mapping[idx_a] = idx_b
            mapping[idx_b] = idx_a


            if a < b:
                ordered_pair = a + b
            else:
                ordered_pair = b + a
            normalized_pairs.append(ordered_pair)

        normalized_pairs.sort()
        self._mapping = tuple(mapping)
        self._pairs = tuple(normalized_pairs)

    @property
    def pairs(self):
        """Return the configured pairs as a sorted, immutable tuple.

        Each two-letter pair is also in alphabetical order. The caller
        should not be able to change the plugboard by changing this result.

        Examples:
            >>> Plugboard(("DC", "BA")).pairs
            ('AB', 'CD')
            >>> Plugboard().pairs
            ()
        """
        return self._pairs

    def swap(self, signal):
        """Map one contact index (0..25) through the plugboard.

        Args:
            signal: Integer contact index; A=0, B=1, C=2, etc.

        Returns:
            The connected contact index. Unplugged contacts remain unchanged.

        Examples:
            >>> board = Plugboard(("AB",))
            >>> (board.swap(0), board.swap(1), board.swap(2))
            (1, 0, 2)
        """
        if not isinstance(signal, int) or isinstance(signal, bool) or not (0 <= signal < 26):
            raise ValueError("Must be an integer in 0..25") #0..25 = 0-25 from UML
        return self._mapping[signal]


class Rotor:
    """A wired substitution permutation that rotates between keypresses.

    ``position`` is a visible A-Z window letter and is the only rotor offset
    in this simplified model (ring settings are fixed at A). The stored
    forward and reverse wirings are *fixed*; rotation changes contact alignment.

    The ``notch`` is a turnover window letter, NOT a wiring character.
    """

    def __init__(self, name, wiring, notch, position="A"):
        """Create a rotor and compute the inverse permutation once.

        Args:
            name: Rotor identifier, e.g. ``"I"``.
            wiring: 26-letter fixed wiring permutation.
            notch: Window letter that triggers turnover, e.g. ``"Q"``.
            position: Starting visible window letter (default A).

        The position setter is used here to validate the initial position.

        Example:
            >>> rotor = Rotor("I", ROTOR_SPECS["I"][0], "Q", "D")
            >>> (rotor.name, rotor.position)
            ('I', 'D')
        """
        self._name = name
        self._forward = _permutation(wiring)
        inverse = [0] * 26
        for i, output in enumerate(self._forward):
            inverse[output] = i




        self._reverse = tuple(inverse)
        self._notch = _index(notch)
        self._position = 0
        self.position = position  # Calls the setter from TODO 2.

    @property
    def name(self):
        """Read-only identifier of this rotor (e.g. I, II, or III).

        >>> Rotor("I", ROTOR_SPECS["I"][0], "Q").name
        'I'
        """
        return self._name

    @property
    def position(self):
        """Visible A-Z window letter; changing it changes the wiring offset.

        Examples:
            >>> rotor = Rotor("I", ROTOR_SPECS["I"][0], "Q", "b")
            >>> rotor.position
            'B'
            >>> rotor.position = "Z"
            >>> rotor.position
            'Z'
            >>> rotor.position = "?"
            Traceback (most recent call last):
            ...
            ValueError: Expected one uppercase letter A-Z
        """
        return ALPHABET[self._position]

    @position.setter
    def position(self, letter):
        """Set the window letter, accepting upper/lowercase input.

        Convert a valid letter to its integer index and store it in
        ``self._position``. Reject invalid inputs with ValueError.
        """
        if not isinstance(letter, str):
            raise ValueError("One uppercase letter from A-Z please")
        
        self._position = _index(letter.upper())

    @property
    def at_notch(self):
        """Whether the current window letter equals the turnover letter.

        Example: Rotor I has its notch at Q.
            >>> rotor = Rotor("I", ROTOR_SPECS["I"][0], "Q", "Q")
            >>> rotor.at_notch
            True
            >>> rotor.advance()
            >>> rotor.at_notch
            False
        """
        return self._position == self._notch

    def advance(self):
        """Rotate the window one letter forward (Z wraps around to A).

        This method does NOT inspect neighbors or decide *which* rotor moves;
        the EnigmaMachine controls that separately.

        Example:
            >>> rotor = Rotor("I", ROTOR_SPECS["I"][0], "Q", "Z")
            >>> rotor.advance()
            >>> rotor.position
            'A'
        """

        self._position += 1
        self._position %= 26

    def forward(self, signal):
        """Traverse rotor wiring on the forward (right-to-left) trip.

        Args:
            signal: Integer contact index from 0 to 25.

        Returns:
            Integer output contact index, accounting for current position.

        Remember: the ring is A, so ``offset = self._position``.
        Do not advance the rotor here; ``EnigmaMachine`` does that first.

        Examples using Rotor I (A=0, E=4, J=9):
            >>> rotor = Rotor("I", ROTOR_SPECS["I"][0], "Q", "A")
            >>> rotor.forward(0)  # A -> E at window A
            4
            >>> rotor.position = "B"
            >>> rotor.forward(0)  # A -> J at window B
            9
        """

        #note to myself: remember from the first part of the handout exercise, ya?
        offset = self._position
        contact = (signal + offset) % 26
        wired_out = self._forward[contact]
        le_variable = wired_out - offset
        return le_variable % 26

    def backward(self, signal):
        """Traverse the same wires in reverse (left-to-right) direction.

        Use the inverse permutation, not ``self._forward``. The rotor does
        not move as the signal passes back through it.

        Examples using Rotor I:
            >>> rotor = Rotor("I", ROTOR_SPECS["I"][0], "Q", "A")
            >>> rotor.backward(4)  # E -> A at window A
            0
            >>> rotor.position = "B"
            >>> rotor.backward(rotor.forward(0))
            0
        """
        offset = self._position
        contact = (signal + offset) % 26
        wired_out = self._reverse[contact]
        le_variable = wired_out - offset
        return le_variable % 26


class Reflector:
    """A fixed reflector whose contacts are connected in disjoint pairs.

    The reflector is an *involution*: reflecting twice yields the original
    contact. Unlike a rotor, it never steps and has no position setting.
    """

    def __init__(self, wiring):
        """Validate the reflector's fixed 26-letter reciprocal wiring.

        Every contact must connect to a *different* contact, and
        ``mapping[mapping[i]] == i`` for every i.

        Examples:
            >>> reflector = Reflector(REFLECTOR_B)
            >>> reflector.reflect(0)  # A -> Y (index 24)
            24
            >>> Reflector(ALPHABET)  # Invalid: contacts map to themselves
            Traceback (most recent call last):
            ...
            ValueError: Reflector must pair different contacts reciprocally
        """
        map = _permutation(wiring)

        for i, partner in enumerate(map):
            if partner == i:
                raise ValueError("Reflector must pair different contacts reciprocally")


            if map[partner] != i:
                raise ValueError("Reflector must pair different contacts reciprocally")
            #if mapping[partner] != i:

        self._mapping = map

    def reflect(self, signal):
        """Return the contact paired with the integer ``signal`` index.

        There is no separate backward operation: the mapping is reciprocal.

        Examples:
            >>> reflector = Reflector(REFLECTOR_B)
            >>> (reflector.reflect(0), reflector.reflect(24))
            (24, 0)
        """
        if not isinstance(signal, int) or isinstance(signal, bool) or not (0 <= signal < 26):
            raise ValueError("Must be an integer in 0..25")
        
        return self._mapping[signal]


class EnigmaMachine:
    """Combine three rotors, a reflector, and a plugboard into one machine.

    This is *composition*: EnigmaMachine delegates individual substitutions
    to its component objects and owns the overall stepping/signal sequence.
    All three rotors have fixed ring setting A.
    """

    def __init__(self, left, middle, right, reflector, plugboard):
        """Store machine parts in left-middle-right order.

        Args:
            left, middle, right: Three Rotor objects of distinct types.
            reflector: A Reflector object.
            plugboard: A Plugboard object.

        Raises:
            ValueError: If the same rotor type is installed twice.

        Example:
            >>> machine = make_machine(positions="ADU")
            >>> machine.positions
            'ADU'
        """
        rotor_names = [left.name, middle.name, right.name]
        le_Set = set(rotor_names)
        i = 3


        if len(le_Set) != i:
            raise ValueError("Rotors must be three distinct types")

        self._left = left #(L) I
        self._middle = middle #(M) II
        self._right = right #(R) III
        self._reflector = reflector #Reflect..duhhhhh
        self._plugboard = plugboard #SWapping in moviee


    @property
    def positions(self):
        """Read-only string of the three visible windows: left-middle-right.

        Example:
            >>> make_machine(positions="BFX").positions
            'BFX'
        """
        return f"{self._left.position}{self._middle.position}{self._right.position}"


    def set_positions(self, letters):
        """Reset all rotor windows to the three letters supplied.

        Convert lowercase to uppercase and validate *all* characters before
        changing any rotor, so a bad input cannot leave a partial update.

        Examples:
            >>> machine = make_machine()
            >>> machine.set_positions("adu")
            >>> machine.positions
            'ADU'
            >>> machine.set_positions("A?A")
            Traceback (most recent call last):
            ...
            ValueError: Expected one uppercase letter A-Z
            >>> machine.positions  # Invalid input must not change positions.
            'ADU'
        """
        if not isinstance(letters, str) or len(letters) != 3:
            raise ValueError("Expected 3 letters A-Z")

        upper_letters = letters.upper()

        #Validate all three letters BEFORE changing naja
        for letter in upper_letters:
            _index(letter)

        self._left.position = upper_letters[0] #open ELAB Aj.Milk for ref
        self._middle.position = upper_letters[1] #the first one he did with Pokemon
        self._right.position = upper_letters[2] #might help you with the access list


    def _step_rotors(self):
        """Advance rotors before encrypting a letter, including double-step.

        IMPORTANT: Read the right and middle at_notch flags *before* moving
        ANY rotor. Then apply these rules:

        * Right advances on every keypress.
        * Middle advances if right OR middle was at its notch.
        * Left advances if middle was at its notch.

        Double-step trace (rotors I-II-III, starting ADU):
            >>> machine = make_machine(positions="ADU")
            >>> machine._step_rotors(); machine.positions
            'ADV'
            >>> machine._step_rotors(); machine.positions
            'AEW'
            >>> machine._step_rotors(); machine.positions
            'BFX'
        """
        middle_at_notch = self._middle.at_notch
        right_at_notch = self._right.at_notch


        if middle_at_notch:
            self._left.advance() 
        #go forward from exercise

        if right_at_notch or middle_at_notch:
            self._middle.advance()
        #double step!!!!!!!!!!!!!!!!!joebhnhegnlmebganmlfebmyrojnhnjonjoethnjwethwnjoh

        self._right.advance()

    def encipher_letter(self, letter):
        """Encrypt one A-Z letter; uppercase input is not required.

        First advance rotors. Then trace the integer signal through:

            plugboard -> right/middle/left forward -> reflector
                      -> left/middle/right backward -> plugboard

        Finally, turn the resulting integer back into an uppercase letter.
        Do not use ``process_text`` here; that method uses this one.

        Example (I-II-III, reflector B, no plugboard, starting AAA):
            >>> machine = make_machine()
            >>> machine.encipher_letter("a")
            'B'
            >>> machine.positions  # Stepping happened first: AAA -> AAB.
            'AAB'
        """
        if not isinstance(letter, str) or len(letter) != 1:
            raise ValueError("expected one letter a-z")

        var1 = letter.upper()
        s1 = _index(var1)
        self._step_rotors()
        s1 = self._plugboard.swap(s1)
        s1 = self._right.forward(s1)
        s1 = self._middle.forward(s1)
        s1 = self._left.forward(s1)
        s1 = self._reflector.reflect(s1)
        #----
        s1 = self._left.backward(s1)
        s1 = self._middle.backward(s1)
        s1 = self._right.backward(s1)
        s1 = self._plugboard.swap(s1)


        return ALPHABET[s1]

    def process_text(self, message):
        """Encrypt a full message and return uppercase letters only.

        Ignore spaces, punctuation, and digits; do not advance a rotor for
        ignored characters. Preserve the rotor state between calls.

        Args:
            message: String containing letters and optional other characters.

        Returns:
            An uppercase A-Z ciphertext string.

        Examples using the standard starting configuration:
            >>> make_machine().process_text("AAAAA")
            'BDZGO'
            >>> make_machine().process_text("HELLO WORLD!")
            'ILBDAAMTAZ'
            >>> machine = make_machine()
            >>> machine.process_text("! 123")
            ''
            >>> machine.positions  # No letters: no stepping.
            'AAA'
        """
        if not isinstance(message, str):
            raise ValueError("Message must be a string")


        encrypted = []
        for char in message.upper():
            if char in ALPHABET:
                var2= self.encipher_letter(char)
                encrypted.append(var2)

        
        return "".join(encrypted)


def make_machine(positions="AAA", pairs=(), order=("I", "II", "III")):
    """Create a configured machine from historical I/II/III rotor wirings.

    Provided for students; the rotor and component classes do the actual work.

    Args:
        positions: Three starting window letters in left-middle-right order.
        pairs: Plugboard letter pairs, e.g. ``("AB", "CD")``.
        order: Three distinct rotor names, from left to right.

    Examples (work after the TODOs are completed):
        >>> machine = make_machine("ADU", order=("I", "II", "III"))
        >>> machine.positions
        'ADU'
        >>> machine = make_machine(positions="aaa", pairs=("AB",))
        >>> machine.positions
        'AAA'
    """
    if not isinstance(order, (tuple, list)) or len(order) != 3 or len(set(order)) != 3:
        raise ValueError("Order must specify three distinct rotor names")
    if not isinstance(positions, str) or len(positions) != 3:
        raise ValueError("Starting windows must be three letters")
    positions = positions.upper()
    for letter in positions:
        _index(letter)
    rotors = []
    for name, letter in zip(order, positions):
        if name not in ROTOR_SPECS:
            raise ValueError(f"Unknown rotor: {name}")
        wiring, notch = ROTOR_SPECS[name]
        rotors.append(Rotor(name, wiring, notch, position=letter))
    return EnigmaMachine(*rotors, Reflector(REFLECTOR_B), Plugboard(pairs))


def main():
    """Run the interactive console demonstration.

    This routine uses ``input()``, so it intentionally has no doctest.
    Use ``python enigma_starter_simplified.py`` for the interactive version.
    """
    print("Enigma I text simulator (simplified: all rings fixed at A)")
    positions = input("Starting windows [AAA]: ").strip().upper() or "AAA"
    pairs = input("Plugboard pairs (e.g. AB CD): ").strip().upper().split()
    try:
        machine = make_machine(positions=positions, pairs=pairs)
        message = input("Message: ")
        print("Output:", machine.process_text(message))
        print("Final windows:", machine.positions)
    except ValueError as error:
        print("Invalid configuration:", error)


if __name__ == "__main__":
    main()
