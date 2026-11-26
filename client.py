import socket, threading, sys, asyncio
from aioconsole import ainput

DISCONNECT_MESSAGE = ["/leave", "/quit", "/bye", "/part", "/exit"]
COMMANDS = ["/list"]
FORMAT = 'utf-8'
HEADER = 64
PORT = 5050
SERVER = socket.gethostbyname(socket.gethostname())
SERVER = SERVER[:-3]
ADDR = (SERVER, PORT)
base = SERVER

disconnected = asyncio.Event()

async def check_for_connection():
    pass

async def check_for_messages():
    reader, writer = await asyncio.open_connection(sock=client)
    while True:
        try:    
            recv_message = await reader.read(2048)
        except (ConnectionResetError, asyncio.IncompleteReadError):
            print("Server has been closed")
            disconnected.set()

            break

        recv_message = recv_message.decode(FORMAT)

        if len(recv_message) != 0:
            print(recv_message)

def send(msg):
    message = msg.encode(FORMAT)
    msg_length = len(message)
    send_length = str(msg_length).encode(FORMAT)
    send_length += b' ' * (HEADER - len(send_length))
    client.send(send_length)
    client.send(message)
 

async def handle_subnet_input():
        SERVERSUB_IDENT = input("Enter Subnet: ")
        while True:
            if len(SERVERSUB_IDENT) > 3:
                SERVERSUB_IDENT = input("Enter Subnet: ")
                handle_subnet_input()
                break
    
            else:
                global SERVER 
                SERVER = base + SERVERSUB_IDENT
                
                global ADDR
                ADDR = (SERVER, PORT)
                
                try:
                    global client
                    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    client.connect(ADDR)
                    username = input("Enter Your Username: ").strip()
                    send(username)
                    check_for_client_messages = asyncio.create_task(check_for_messages())                   
                
                except ConnectionRefusedError:
                    print("Not a valid Subnet\n")
                    print("Try Again")
                    await handle_subnet_input()
                    break
                
                except OSError:
                    print("Not a valid Subnet\n")
                    print("Try Again")
                    await handle_subnet_input()
                    break
                
                else:
                    break

async def chat_input():
    while True:
        message = await ainput("")

        if message in DISCONNECT_MESSAGE:
            send(message)
            print(f"Disconnected from {ADDR}")
            disconnected.set()
            check_for_client_messages.cancel()
            sys.exit()
            break
    
        else:
            send(message)


async def main(): #change to async :steam_happy:
    await handle_subnet_input()
    await_chat_input = asyncio.create_task(chat_input())
    await disconnected.wait()
    await_chat_input.cancel()
asyncio.run(main())