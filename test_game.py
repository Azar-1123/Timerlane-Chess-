from game import Game, to_xy


def test_coordinate_parser():
    assert to_xy("A1") == (0, 0)
    assert to_xy("L12") == (11, 11)


def test_simple_move():
    g = Game()
    out = g.move("B2", "B3")
    assert "Moved" in out


def test_illegal_move_blocked_by_pattern():
    g = Game()
    out = g.move("B2", "B5")
    assert "Illegal" in out
