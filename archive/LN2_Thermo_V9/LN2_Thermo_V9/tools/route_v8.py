#!/usr/bin/env python3
"""Pont entre l'autorouteur (tools/_routes_v8.py) et gen_v8.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def build(P, route, via):
    import _routes_v8
    _routes_v8.apply(P, route, via)
