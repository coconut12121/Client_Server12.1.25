import os
import socket
from pathlib import Path
PORT = 5143
IP = "127.0.0.1"
ServerFolder = r"C:\Users\Ivri Kazzaz\OneDrive\Desktop\Server3Storage"
ServerSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
ServerSocket.bind((IP, PORT))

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
    return(file_name,int(file_size), leftover)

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

def RecieveFileName():
    data = conn.recv(1024)
    file_name_binary, leftover = data.split(b"\n", 1)
    file_name = file_name_binary.decode()
    return file_name, leftover

def IsFileNameFile(file_name, file):
    if(file_name == os.path.basename(file)): 
        return True

def GetFilePath(file_name, file_storage):
    folder = Path(file_storage)
    for item in folder.iterdir():
        if(item.is_file() and IsFileNameFile(str(file_name), item)):
            return item
        if(item.is_dir()):
            GetFilePath(file_name, item)

def SendFile(file, conn):
    if not os.path.isfile(file):
        print("file does not exist")
        return
    file_name = os.path.basename(file)
    file_size = os.path.getsize(file)
    header = (file_name + " " + str(file_size) + "\n").encode("utf-8")
    conn.sendall(header)
    with open(file, "rb") as f:
        while True:
            chuck = f.read(1024)
            if not chuck:
                break
            conn.sendall(chuck)

ServerSocket.listen()
print("server is listening")
conn, addr = ServerSocket.accept()
print("connected to: ", addr)
if not os.path.exists(ServerFolder):
    os.mkdir(ServerFolder)
while True:
    start = conn.recv(1).decode("utf-8")
    #upload
    if(start == "1"):
        print("started 1")
        file_name, file_size, leftover = ReceiveHeader(conn)
        full_path = os.path.join(ServerFolder, file_name)
        ReceiveFile(conn, full_path, file_size, leftover)
    #download
    if(start == "2"):
        print("started 2")
        file_name, leftover = RecieveFileName()
        print("received head")
        file_path = GetFilePath(file_name, ServerFolder)
        if not file_path:
            print("file does not exist")
        else:    
            SendFile(file_path, conn)    






    