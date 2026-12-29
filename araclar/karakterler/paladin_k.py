# -*- coding: utf-8 -*-
"""Paladinin kadın hâli: aynı zırh, dar omuz, kâğıttaki kısa sarı saç. Biçimin hepsi paladin.py'de."""
from .paladin import *
from . import paladin as _p

def yap(): return _p.yap(kadin=True)
