import sys
import os
import subprocess
import threading
from socket import *
from constants import OP_CODE


def byte_stuffing(byte_stream=None, **args):
    if byte_stream != None:
        args["socket"].send(bytearray(b'\x00'+ args["flag"] + bytearray(byte_stream, 'utf-8') + b'\x00'))
    else:
        args["socket"].send(bytearray(b'\x00'+ args["flag"] + b'\x00'))
def get_msg(socket):
    msg_buffer = bytearray()
    while 1:
        data = socket.recv(1)
        if data == b'\x00':
            if len(msg_buffer) > 0:
                print(f"{msg_buffer.decode('utf-8')}")
                msg_buffer = b''
                return
            else:
                continue
        else:
            msg_buffer.extend(data)

def main():

    hostname, port = sys.argv[1], int(sys.argv[2])
    #create socket and connect to <host> on <port>
    client_socket = socket(AF_INET, SOCK_STREAM)
    client_socket.connect((hostname,port))

    while 1:
        req = input("ftp >> ").strip(" ")
        cmd = req.split()
        if cmd[0] == "ls":
            if len(cmd) == 1:
                byte_stuffing(socket=client_socket, flag=OP_CODE[cmd[0]])
                byte = client_socket.recv(6)
                print(len(byte))
                print(byte)
                [print(bytes([x])) for x in byte]
                print(f"byte: ${byte[3:5]}, int: ${int.from_bytes(byte[3:5],'big')}")
                ephemeral_port = int.from_bytes(byte[3:5], "big")
                ephemeral_socket = socket(AF_INET,SOCK_STREAM)
                ephemeral_socket.connect((hostname, ephemeral_port))
                get_msg(ephemeral_socket)
            else:
                print(f"{req}: too many arguments.")
        elif cmd[0] == "get":
            if len(cmd) == 2:
                byte_stuffing(cmd[1], socket=client_socket, flag=OP_CODE[cmd[0]])
                byte = client_socket.recv(6)
                ephemeral_port = int.from_bytes(byte[3:5],"big")
                ephemeral_socket = socket(AF_INET,SOCK_STREAM)
                ephemeral_socket.connect((hostname, ephemeral_port))
                data = ephemeral_socket.recv(1)
                if data != b'':
                    with open(cmd[1], 'wb') as file:
                        while 1:
                            file.write(data)
                            if data:
                                data = ephemeral_socket.recv(1)
                            else:
                                break
                    file.close()
                else:
                    print(f"{cmd[1]}: file does not exist")
                ephemeral_socket.close()
            else:
                print(f"{req}: invalid command")

        elif cmd[0] == "put":
            if len(cmd) == 2:
                if os.path.exists(cmd[1]):
                    byte_stuffing(cmd[1], socket=client_socket, flag=OP_CODE[cmd[0]])
                    byte = client_socket.recv(6)
                    ephemeral_port = int.from_bytes(byte[3:5],"big")
                    ephemeral_socket = socket(AF_INET,SOCK_STREAM)
                    ephemeral_socket.connect((hostname, ephemeral_port))
                    with open(cmd[1], 'rb') as file:
                        ephemeral_socket.sendall(file.read())
                    ephemeral_socket.close()
                else:
                    print(f"{cmd[1]}: file does not exist")
            else:
                print(f"{req}: invalid command")

        elif cmd[0] == "exit":
            if len(cmd) == 1:
                byte_stuffing(socket=client_socket, flag=OP_CODE[cmd[0]])
                client_socket.close()
                sys.exit(0)
            else:
                print(f"{req}: invalid command")
        else:
            print("Invalid argument. Use get, put, ls, or exit commands")

if __name__ == '__main__':
    main()
