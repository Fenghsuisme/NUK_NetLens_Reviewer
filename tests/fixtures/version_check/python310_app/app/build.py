
from distutils.version import LooseVersion
import configparser
from datetime import datetime


def newer(a, b):
    return LooseVersion(a) > LooseVersion(b)


def load_config(path):

    cp = configparser.SafeConfigParser()
    cp.read(path)
    return cp


def stamp():

    return datetime.utcnow().isoformat()
