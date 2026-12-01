import os

def ping_host(host):
    os.system("ping -c 4 " + host)
