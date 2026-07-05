"""Static name pools and deterministic cosmetic helpers for the generator.

Deliberately fictional club/city names so the dataset is unambiguously synthetic
and free of trademarks. Colours are derived from a hue wheel so 64 teams each get
a distinct, stable identity without hand-listing every palette.
"""

from __future__ import annotations

import colorsys

LEAGUES = [
    # (id, name, country, tier, cities)
    (
        "prime-league",
        "Prime League",
        "England",
        1,
        ["Ashford", "Brighton Bay", "Coventry Hills", "Deepvale", "Elmwood", "Frampton",
         "Greyport", "Harrowgate", "Ironbridge", "Kingsmere", "Langford", "Marlow",
         "Northwick", "Pemberton", "Redcliff", "Stonebury"],
    ),
    (
        "liga-nova",
        "Liga Nova",
        "Spain",
        1,
        ["Almeria Sol", "Barcala", "Cadenza", "Duraluz", "Estival", "Ferrera",
         "Granluz", "Herrero", "Isabela", "Javea", "Loralta", "Montera",
         "Navarés", "Olvera", "Pinyol", "Ravel"],
    ),
    (
        "serie-alta",
        "Serie Alta",
        "Italy",
        1,
        ["Arezzano", "Bellano", "Corvara", "Doria", "Fiorenza", "Genarra",
         "Larino", "Molveno", "Nervi", "Ortona", "Palena", "Rovina",
         "Sestri", "Trevi", "Ulmeto", "Varenna"],
    ),
    (
        "bundes-pro",
        "Bundes Pro",
        "Germany",
        1,
        ["Adlerberg", "Brunnstadt", "Dornheim", "Eichwald", "Falkensee", "Grünthal",
         "Hafenstadt", "Königsau", "Lindhof", "Moorbach", "Nordhelm", "Ostheim",
         "Rheinau", "Steinberg", "Talheim", "Wolkenburg"],
    ),
]

TEAM_SUFFIXES = ["FC", "United", "City", "Athletic", "Rovers", "Town", "SC", "Union"]

FIRST_NAMES = [
    "Léo", "Marco", "Diego", "Kai", "Rúben", "Youssef", "Tomas", "Andrés", "Niklas",
    "Federico", "Mateo", "Ivan", "Luka", "Emir", "Nathan", "Julien", "Pedro", "Sander",
    "Milan", "Oskar", "Rafael", "Aaron", "Bruno", "Enzo", "Hugo", "Amir", "Viktor",
    "Samuel", "Théo", "Nico", "Adrian", "Malik", "Ismael", "Dario", "Kylian", "Noah",
]

LAST_NAMES = [
    "Almeida", "Berg", "Costa", "Duarte", "Engel", "Ferrari", "Gómez", "Hansen",
    "Ilić", "Janssen", "Kovač", "Larsson", "Moretti", "Novak", "Oliveira", "Petrov",
    "Quintero", "Rossi", "Silva", "Torres", "Ünal", "Vermeer", "Weber", "Xhaka",
    "Yilmaz", "Zieler", "Bauer", "Conti", "Dahl", "Esposito", "Fischer", "Grimaldo",
    "Haaland", "Ndiaye", "Pérez", "Sørensen", "Vidal", "Werner", "Adeyemi", "Bellini",
]

REFEREES = [
    "M. Oliver", "D. Coote", "A. Marciniak", "C. Turpin", "F. Zwayer", "S. Orsato",
    "J. Gil Manzano", "B. Kuipers", "A. Taylor", "R. Madden", "P. Bankes", "T. Robinson",
]


def team_colors(index: int) -> tuple[str, str]:
    """Distinct primary + darker secondary colour for a team, stable by index."""
    hue = (index * 0.61803398875) % 1.0  # golden-ratio spacing => maximally distinct
    r, g, b = colorsys.hls_to_rgb(hue, 0.55, 0.72)
    primary = "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))
    r2, g2, b2 = colorsys.hls_to_rgb(hue, 0.28, 0.6)
    secondary = "#%02x%02x%02x" % (int(r2 * 255), int(g2 * 255), int(b2 * 255))
    return primary, secondary


def short_code(name: str) -> str:
    cleaned = "".join(c for c in name if c.isalpha() or c.isspace())
    words = cleaned.split()
    if len(words) >= 2:
        return (words[0][:2] + words[-1][:1]).upper()
    return name[:3].upper()
