import importlib.machinery
import sqlite3
from datetime import datetime


def open_db(path):
    return sqlite3.connect(path, 10.0)


def parse_day(s):
    return datetime.strptime(s, "%m-%d")


def parse_date(s):
    return datetime.strptime(s, "%Y-%m-%d")


def load_plugin(path):
    loader = importlib.machinery.SourceFileLoader("plugin", path)
    return loader.load_module()
