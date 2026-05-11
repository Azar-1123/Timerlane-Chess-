#!/usr/bin/env python3
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

FILES = "ABCDEFGHIJKL"
BOARD_SIZE = 12

Pos = Tuple[int, int]


@dataclass
class Unit:
    name: str
    faction: str  # 'K' or 'S'
    hp: int
    attack: int
    defense: int
    move_type: str
    move_max: int
    commander: bool = False


def to_xy(coord: str) -> Pos:
    coord = coord.strip().upper()
    if len(coord) < 2:
        raise ValueError("Coordinate must look like A1")
    file_ch = coord[0]
    if file_ch not in FILES:
        raise ValueError("File must be A-L")
    try:
        rank = int(coord[1:])
    except ValueError as exc:
        raise ValueError("Rank must be numeric") from exc
    if not (1 <= rank <= BOARD_SIZE):
        raise ValueError("Rank must be 1-12")
    return FILES.index(file_ch), rank - 1


def to_coord(pos: Pos) -> str:
    x, y = pos
    return f"{FILES[x]}{y+1}"


class Game:
    def __init__(self) -> None:
        self.round = 1
        self.turn = "K"
        self.board: Dict[Pos, Unit] = {}
        self._seed_units()

    def _seed_units(self) -> None:
        self.board[to_xy("B2")] = Unit("Squire", "K", 8, 3, 2, "step", 1)
        self.board[to_xy("D2")] = Unit("Lancer", "K", 10, 5, 2, "line", 3)
        self.board[to_xy("F2")] = Unit("Marshal", "K", 12, 4, 3, "king", 1, commander=True)
        self.board[to_xy("H2")] = Unit("Archer", "K", 7, 4, 1, "step", 1)

        self.board[to_xy("E11")] = Unit("Raider", "S", 8, 4, 1, "king", 4)
        self.board[to_xy("G11")] = Unit("Cataphract", "S", 11, 5, 3, "line", 2)
        self.board[to_xy("I11")] = Unit("Khan", "S", 11, 4, 2, "king", 3, commander=True)
        self.board[to_xy("K11")] = Unit("HorseArcher", "S", 7, 4, 1, "king", 3)

    def _clear_line(self, src: Pos, dst: Pos) -> bool:
        sx, sy = src
        dx, dy = dst
        step_x = 0 if dx == sx else (1 if dx > sx else -1)
        step_y = 0 if dy == sy else (1 if dy > sy else -1)
        x, y = sx + step_x, sy + step_y
        while (x, y) != (dx, dy):
            if (x, y) in self.board:
                return False
            x += step_x
            y += step_y
        return True

    def legal_move(self, src: Pos, dst: Pos) -> bool:
        unit = self.board[src]
        sx, sy = src
        dx, dy = dst
        mx, my = abs(dx - sx), abs(dy - sy)
        if src == dst:
            return False

        if unit.move_type == "step":
            return mx + my == 1
        if unit.move_type == "line":
            if mx and my:
                return False
            dist = mx + my
            return 1 <= dist <= unit.move_max and self._clear_line(src, dst)
        if unit.move_type == "king":
            return max(mx, my) <= unit.move_max
        return False

    def resolve_combat(self, attacker: Unit, defender: Unit) -> Tuple[bool, bool]:
        atk_damage = max(1, attacker.attack - defender.defense)
        defender.hp -= atk_damage
        defender_dead = defender.hp <= 0
        if defender_dead:
            return True, False

        counter = max(1, defender.attack - attacker.defense)
        attacker.hp -= counter
        attacker_dead = attacker.hp <= 0
        return False, attacker_dead

    def move(self, from_c: str, to_c: str) -> str:
        src, dst = to_xy(from_c), to_xy(to_c)
        if src not in self.board:
            return "No unit at source."
        actor = self.board[src]
        if actor.faction != self.turn:
            return "That unit belongs to the other player."
        if not self.legal_move(src, dst):
            return "Illegal movement pattern."
        target = self.board.get(dst)
        if target and target.faction == actor.faction:
            return "Destination occupied by ally."

        del self.board[src]
        if not target:
            self.board[dst] = actor
            return f"Moved {actor.name} to {to_c.upper()}."

        defender_died, attacker_died = self.resolve_combat(actor, target)
        if defender_died:
            del self.board[dst]
            if not attacker_died:
                self.board[dst] = actor
            return f"{actor.name} defeated {target.name}."
        if attacker_died:
            return f"{actor.name} was defeated by counterattack."

        self.board[src] = actor
        return f"{actor.name} attacked {target.name}; both survived."

    def winner(self) -> Optional[str]:
        alive = {u.faction for u in self.board.values() if u.commander}
        if alive == {"K", "S"}:
            return None
        return "Kingdom Order" if alive == {"K"} else "Steppe Vanguard" if alive == {"S"} else "Draw"

    def end_turn(self) -> None:
        self.turn = "S" if self.turn == "K" else "K"
        if self.turn == "K":
            self.round += 1

    def render(self) -> str:
        rows: List[str] = [f"Round {self.round} — {'Kingdom' if self.turn == 'K' else 'Steppe'}"]
        for y in range(BOARD_SIZE - 1, -1, -1):
            cells = [f"{y+1:>2}"]
            for x in range(BOARD_SIZE):
                u = self.board.get((x, y))
                cells.append(" . " if not u else f"{u.faction}{u.name[0]}")
            rows.append(" ".join(cells))
        rows.append("   " + "  ".join(FILES))
        return "\n".join(rows)


def main() -> None:
    game = Game()
    print("Timerlane Chess CLI. Commands: board, units, move A1 B1, end, quit")
    print(game.render())
    while True:
        if game.winner():
            print(f"Game over: {game.winner()}")
            return
        raw = input("> ").strip()
        if not raw:
            continue
        cmd = raw.lower()
        if cmd == "quit":
            return
        if cmd == "board":
            print(game.render())
            continue
        if cmd == "units":
            for pos, unit in sorted(game.board.items(), key=lambda p: (p[0][1], p[0][0])):
                if unit.faction == game.turn:
                    print(f"{unit.name:12} {to_coord(pos)} HP:{unit.hp}")
            continue
        if cmd == "end":
            game.end_turn()
            print(game.render())
            continue
        if cmd.startswith("move "):
            parts = raw.split()
            if len(parts) != 3:
                print("Usage: move <from> <to>")
                continue
            try:
                print(game.move(parts[1], parts[2]))
            except ValueError as err:
                print(f"Input error: {err}")
            continue
        print("Unknown command.")


if __name__ == "__main__":
    main()
