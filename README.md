# Simplified Enigma I Simulator

Helloo!

ENIGMA, gosh I love the name so much, anyway, I hope you have a nice day.

The project itself is actually pretty interesting, much more interesting than tinkering with Pokemon because I've never played one before but anyways, very much entertained over all. Love that professor gave us movie to watch for prepping ourselves.

As for the project phase 1, all is well, doctests and unittests. There is a default for some of the interface input asked. of course, we only have 3 rotors from left to right.

To run the thing,
open enigma.py as required naming from handout

python -m doctest -v enigma.py
python -m unittest -v test_enigma_public_simplified.py
python -m unittest -v test_enigma_student.py

--------------------

and these are the limitations
Project limitations:

+ All rotor ring settings are fixed at A.

+ Only historical Rotors I, II, and III and Reflector B are supported.

+ Spaces, numbers, and punctuation are ignored and stripped out without stepping the rotors.

+ It runs in a text-based console only (no graphical keyboard or lampboard).