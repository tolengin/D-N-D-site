# -*- coding: utf-8 -*-
"""Monk, kadın hâli: aynı kıyafet, kâğıttaki yüz ve kazınmış saç (biçim monk.py'de)"""
from .monk import SILAH, yap as _yap

def yap(): return _yap(kadin=True)
