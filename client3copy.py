import os
import socket
from pathlib import Path
PORT = 5143
IP = "127.0.0.1"
ClientSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
ClientSocket.connect((IP, PORT))

def SendFile():
    file = input("enter file's path")
    if not os.path.isfile(file):
        print("file does not exist")
        return
    file_name = os.path.basename(file)
    file_size = os.path.getsize(file)
    header = (file_name + " " + str(file_size) + "\n").encode("utf-8")
    ClientSocket.sendall(header)
    with open(file, "rb") as f:
        while True:
            chuck = f.read(1024)
            if not chuck:
                break
            ClientSocket.sendall(chuck)

def SendName(file_name):
    ClientSocket.sendall((file_name + "\n").encode("utf-8"))     
    print("name sent") 

def ReceiveFile(conn, file_path, file_size, leftover):
    remaning = file_size - len(leftover)
    with open(file_path, "wb") as f:
        f.write(leftover)
        while(remaning>0):
            data = conn.recv(min(remaning, 1024))
            f.write(data)
            remaning -= len(data)
            if(remaning < 0):
                raise ValueError("file smaller than expected")
            if not data:
                raise ConnectionError("connection error")      
    print("file receives")                

def ReceiveHeader(conn):
    buffer = b""
    while(b"\n" not in buffer):
        data = conn.recv(1024)
        if not data:
            raise ConnectionError("connection error")
        buffer += data
    header_bytes, leftover = buffer.split(b"\n", 1)
    header = header_bytes.decode("utf-8").strip()
    file_name, file_size = header.rsplit(" ", 1)
    print("head received")
    return(int(file_size), leftover)
    
while True:
    process = input("Upload or download? 1/2")
    if(process == "1"):
        ClientSocket.sendall(b"1")
        SendFile()

    if(process == "2"):    
        ClientSocket.sendall(b"2")
        file_name = input("enter file name for download")
        SendName(file_name)
        file_size, leftover = ReceiveHeader(ClientSocket)
        downloads = r"C:\Users\Ivri Kazzaz\Downloads" 
        downloadspath = os.path.join(downloads, file_name)
        ReceiveFile(ClientSocket, downloadspath, file_size, leftover)

    cont = input("continue? y/n") 
    if(cont != "y"):
        break   
