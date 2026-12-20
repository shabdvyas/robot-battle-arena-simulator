#!/usr/bin/env python3
"""
Robot Battle Arena Simulator
============================
Build robots from chassis, weapons and armour, then run a single-elimination
arena tournament bracket to crown a champion.

Author: Shabd Vyas — AI Engineer (https://shabdvyas.in)
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Weapon:
    name: str
    damage: int
    accuracy: float      # 0.0 - 1.0
    energy_cost: int
    crit_chance: float = 0.10


@dataclass(frozen=True)
class Armour:
    name: str
    defence: int         # flat damage reduction
    weight: int          # slows the robot down


WEAPONS = [
    Weapon("Spinning Blade", 22, 0.78, 14, 0.15),
    Weapon("Flamethrower", 18, 0.85, 18, 0.05),
    Weapon("Hydraulic Crusher", 30, 0.62, 22, 0.20),
    Weapon("Laser Cannon", 26, 0.80, 26, 0.12),
    Weapon("Hammer Arm", 24, 0.72, 16, 0.18),
    Weapon("Drill Lance", 20, 0.88, 12, 0.10),
    Weapon("EMP Blaster", 15, 0.82, 20, 0.08),
    Weapon("Saw Disc", 21, 0.80, 13, 0.14),
]
ARMOURS = [
    Armour("Titanium Plate", 7, 30),
    Armour("Carbon Shell", 4, 12),
    Armour("Reactive Mesh", 5, 18),
    Armour("Ceramic Composite", 6, 22),
    Armour("Light Alloy", 3, 8),
]


@dataclass
class Robot:
    name: str
    weapon: Weapon
    armour: Armour
    max_hp: int = 120
    speed: int = 50
    hp: int = field(init=False)
    energy: int = 100
    wins: int = 0
    stunned: bool = False

    def __post_init__(self) -> None:
        self.hp = self.max_hp

    @property
    def initiative(self) -> int:
        return self.speed - self.armour.weight // 2

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def reset_for_match(self) -> None:
        self.hp = self.max_hp
        self.energy = 100
        self.stunned = False

    def describe(self) -> str:
        return (f"{self.name}: {self.weapon.name} (dmg {self.weapon.damage}) + "
                f"{self.armour.name} (def {self.armour.defence}) | "
                f"HP {self.max_hp} | speed {self.speed}")

    def attack(self, target: "Robot", rng: random.Random) -> str:
        if self.stunned:
            self.stunned = False
            return f"{self.name} is stunned and loses its turn!"
        if self.energy < self.weapon.energy_cost:
            self.energy = min(100, self.energy + 30)
            return f"{self.name} recharges energy ({self.energy}%)."
        self.energy -= self.weapon.energy_cost
        dodge = max(0.0, (target.initiative - 30) / 400.0)
        if rng.random() > self.weapon.accuracy - dodge:
            return f"{self.name} swings its {self.weapon.name} — MISS!"
        crit = rng.random() < self.weapon.crit_chance
        raw = self.weapon.damage * (1.8 if crit else 1.0)
        dealt = max(1, int(raw * rng.uniform(0.8, 1.2)) - target.armour.defence)
        target.hp -= dealt
        extra = ""
        if self.weapon.name == "EMP Blaster" and rng.random() < 0.35:
            target.stunned = True
            extra = f" {target.name} is EMP-stunned!"
        tag = " CRITICAL!" if crit else ""
        return (f"{self.name} hits {target.name} with {self.weapon.name} "
                f"for {dealt} damage{tag} ({target.name} HP {max(0, target.hp)}){extra}")


def build_roster(rng: random.Random) -> list[Robot]:
    names = ["IronViper", "MechaMauler", "SteelTornado", "RoboRaptor",
             "TitanCrush", "VoltVandal", "GearGrinder", "NanoKnight"]
    roster = []
    for i, name in enumerate(names):
        roster.append(Robot(
            name=name,
            weapon=WEAPONS[i % len(WEAPONS)],
            armour=ARMOURS[rng.randrange(len(ARMOURS))],
            max_hp=rng.randint(105, 140),
            speed=rng.randint(38, 68),
        ))
    return roster


def fight(a: Robot, b: Robot, rng: random.Random, verbose: bool = True) -> Robot:
    a.reset_for_match()
    b.reset_for_match()
    first, second = (a, b) if a.initiative >= b.initiative else (b, a)
    if verbose:
        print(f"\n⚔️  {a.name} vs {b.name}  (first strike: {first.name})")
    for round_no in range(1, 31):
        for attacker, defender in ((first, second), (second, first)):
            if not attacker.alive:
                continue
            line = attacker.attack(defender, rng)
            if verbose:
                print(f"  R{round_no}: {line}")
            if not defender.alive:
                attacker.wins += 1
                if verbose:
                    print(f"  💥 {defender.name} is destroyed! {attacker.name} wins.")
                return attacker
    winner = a if a.hp >= b.hp else b  # judges' decision
    winner.wins += 1
    if verbose:
        print(f"  ⏱️  Time! Judges award the match to {winner.name}.")
    return winner


def run_tournament(robots: list[Robot], rng: random.Random) -> Robot:
    print("=" * 64)
    print("ROBOT BATTLE ARENA — TOURNAMENT")
    print("=" * 64)
    for robot in robots:
        print(" ", robot.describe())
    round_names = {8: "QUARTER-FINALS", 4: "SEMI-FINALS", 2: "GRAND FINAL"}
    contenders = robots[:]
    rng.shuffle(contenders)
    while len(contenders) > 1:
        print(f"\n{'#' * 20} {round_names.get(len(contenders), 'ROUND')} {'#' * 20}")
        winners = []
        for i in range(0, len(contenders), 2):
            winners.append(fight(contenders[i], contenders[i + 1], rng))
        contenders = winners
    champion = contenders[0]
    print("\n" + "=" * 64)
    print(f"🏆 CHAMPION: {champion.name} ({champion.wins} wins) "
          f"with its {champion.weapon.name}!")
    print("Final standings by wins:")
    for robot in sorted(robots, key=lambda r: -r.wins):
        print(f"  {robot.name}: {robot.wins} win(s)")
    return champion


def main() -> None:
    rng = random.Random(2026)
    run_tournament(build_roster(rng), rng)


if __name__ == "__main__":
    main()
