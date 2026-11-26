import socket, threading, sys, asyncio
from aioconsole import ainput

DISCONNECT_MESSAGE = ["/leave", "/quit", "/bye", "/part", "/exit"]
COMMANDS = ["/list", "/ban", "/kick", "/ip", "/stop"]
FORMAT = 'utf-8'
HEADER = 64
PORT = 5050
SERVER = socket.gethostbyname(socket.gethostname())
ADDR = (SERVER, PORT)

clients = {}

disconnect = asyncio.Event()

async def send_to(writer, text):
    writer.write(text.encode(FORMAT))
    await writer.drain()


async def broadcast(text):
    for writer, _ in list(clients.values()):
        try:
            await send_to(writer, text)
        except ConnectionError:
            pass


async def read_message(reader):
    header = await reader.readexactly(HEADER)          # raises IncompleteReadError on disconnect
    length = int(header.decode(FORMAT).strip())
    data = await reader.readexactly(length)
    return data.decode(FORMAT)

async def handle_client(reader, writer):
    addr = writer.get_extra_info("peername")
    username = None
    print(f"[{addr}] has joined.")

    try:
        # First message(s) = username
        while True:
            name = (await read_message(reader)).strip()
            if not name or name in clients:
                await send_to(writer, f"The Username: {name} is already taken, "
                                      f"please choose something different\n")
                continue
            break

        username = name
        clients[username] = (writer, addr)
        await broadcast(f"{username} has joined\n")

        # Chat loop
        while True:
            msg = await read_message(reader)

            if msg in DISCONNECT_MESSAGE:
                break
            elif msg == "/list":
                await send_to(writer, f"Users that are online: {list(clients)}")
            else:
                print(f"[{username}]: {msg}")
                await broadcast(f"[{username}]: {msg}")

    except (asyncio.IncompleteReadError, ConnectionError):
        pass                                           # client vanished

    finally:
        if username and clients.pop(username, None):
            await broadcast(f"[{username}] has left\n")
        writer.close()
        print(f"[SERVER] ACTIVE CONNECTIONS: {len(clients)}")

async def servers_input(stop):
    while True:
        message = await ainput()

        if message in COMMANDS and message == "/stop":
            for writer, _ in list(clients.values()):
                writer.close()
            stop.set()
            return

        elif message == "/list":
            print(list(clients))

        elif message.startswith("/kick "):
            name = message[len("/kick "):].strip()
            if name in clients:
                writer, _ = clients.pop(name)
                await broadcast(f"[{name}] was kicked\n")
                writer.close()
            else:
                print("User not found, Try Again")

        elif message.startswith("/ip "):
            name = message[len("/ip "):].strip()
            if name in clients:
                print(f"User Found: {name}\nIP: {clients[name][1][0]}")
            else:
                print("User Not Found, Try Again")

        else:
            print(f"[SERVER]: {message}")
            await broadcast(f"[SERVER]: {message}")



async def main():
    server = await asyncio.start_server(handle_client, SERVER, PORT)
    print(f"[SERVER] ONLINE AVAILABLE ON: {(SERVER, PORT)}")

    stop = asyncio.Event()
    input_task = asyncio.create_task(servers_input(stop))

    await stop.wait()
    server.close()
    await server.wait_closed()
    input_task.cancel()


try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
