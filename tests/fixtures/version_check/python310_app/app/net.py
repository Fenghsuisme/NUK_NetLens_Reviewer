
import asyncore

import telnetlib
import asyncio
import socket
import ssl


class Echo(asyncore.dispatcher):
    pass


def open_tls(host):
    sock = socket.create_connection((host, 443))

    return ssl.wrap_socket(sock)


def login(host, user):
    tn = telnetlib.Telnet(host)
    tn.write(user.encode() + b"
")
    return tn


async def ping():
    return 1


def run_ping():

    loop = asyncio.get_event_loop()
    return loop.run_until_complete(ping())
