# Legacy packaging entry kept for the on-prem installer (builds an sdist for the clinic NAS).
from distutils.core import setup

setup(
    name="xingan-notify",
    version="1.4.2",
    packages=["notify"],
    install_requires=["Flask==2.0.3", "requests==2.31.0"],
)
