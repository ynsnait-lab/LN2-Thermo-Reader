#!/usr/bin/env python3
"""Routage V7 — appliqué par l'autorouteur (tools/autoroute_v7.py) qui écrit
tools/_routes_v7.py. Ici on se contente de charger ce fichier s'il existe."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))

def build(P, route, via):
    f = os.path.join(HERE, "_routes_v7.py")
    if os.path.exists(f):
        ns = {}
        exec(open(f).read(), ns)
        ns["apply"](P, route, via)
    # --- raccords manuels (pastilles enclavées : pins milieu SOT-563) ---
    # SW_BOOST : U4.5 (pin milieu bas, 26,41.35) -> L3.2 (self 1uH)
    route("SW_BOOST", 0.35, "F.Cu", [(26.0, 41.35), (26.0, 39.9), (21.8, 39.9)])
