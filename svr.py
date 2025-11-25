import sys
import os
import subprocess
import threading
from socket import *
from subprocess import PIPE
from constants import OP_CODE


def data_connection(sock):
    ephemeral_socket = socket(AF_INET, SOCK_STREAM)
    ephemeral_socket.bind(('',0))
    ephemeral_socket.listen(1)
    port = ephemeral_socket.getsockname()[1]
    sock.send(bytearray(b'\x00'+ b'x\01' + port.to_bytes(2,"big") + b'\x00')) #where \x01 creates the connection
    try:
        client_sock, addr = ephemeral_socket.accept()
        return client_sock
    except:
        print("Failed to make connection.")
        return None



def parse(client_socket, msg_buffer):
    if msg_buffer[1] == int.from_bytes(OP_CODE["ls"], "big"): #ls
        conn = data_connection(client_socket)
        if conn != None:
            conn.send(str.encode(f"\x00{subprocess.run(['ls','./files'],stdout=PIPE,stderr=PIPE,universal_newlines=True).stdout}\x00"))

        else:
            print("client couldn't connect to server")
            return
    elif msg_buffer[1] == int.from_bytes(OP_CODE["get"], "big"): #get
        conn = data_connection(client_socket)
        if conn != None:
            filepath = os.path.join('./files',msg_buffer[2:-1].decode('utf-8'))
            if os.path.exists(filepath):
                with open(filepath, 'rb') as file:
                    conn.sendall(file.read())
                file.close()
            else:
                print(f"{filepath}: file does not exist.")
        else:
            print("client couldn't connect to server")
            return

    elif msg_buffer[1] == int.from_bytes(OP_CODE["put"], "big"): #put
        conn = data_connection(client_socket)
        if conn != None:
            filepath = os.path.join('files', msg_buffer[2:-1].decode('utf-8'))
            with open(filepath, 'wb') as file:
                while 1:
                    data = conn.recv(1)
                    if data:
                        file.write(data)
                    else:
                        break
                file.close()
        else:
            print("client couldn't connect to server")
            return
    elif msg_buffer[1] == int.from_bytes(OP_CODE["exit"], "big"): #exit
        print("CLOSING CONNECTION...GOODBYE")

    else:
        print(f"{msg_buffer}: contains incorrect op-code byte")

def in_stream(c_socket, addr):
    buffer = bytearray()
    while 1:
        data = c_socket.recv(1)
        if data == b'':
            break
        buffer.extend(data)
        if data == b'\x00':
            if len(buffer) > 1:
                threading.Thread(target=parse, args=(c_socket,buffer)).start()
                buffer = bytearray(0)

            else:
                continue

def main():
    if len(sys.argv) < 2:
        return
    if not sys.argv[1].isdigit():
        return
    svr_port = int(sys.argv[1])
    print("STARTING SERVER...")
    svr_socket = socket(AF_INET, SOCK_STREAM)
    svr_socket.bind(('',svr_port))
    svr_socket.listen(1)
    print("WAITING FOR CLIENT")
    while 1:
        client_socket, addr = svr_socket.accept()
        print("CONNECTION SUCCESSFUL")
        threading.Thread(target=in_stream, args=(client_socket, addr)).start()


if __name__ == '__main__':
    main()
