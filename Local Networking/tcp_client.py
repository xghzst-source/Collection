import socket, threading

class Client:
    empty_socket = lambda self=None: socket.socket()
    udp_socket = lambda self=None: socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    tcp_socket = lambda self=None: socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    session_log = "session_log.txt"


    def __init__(self, server_ip: str, server_port: int, max_timeout=5):
        self.server_ip, self.server_port = server_ip, server_port
        self.server_addr = (server_ip, server_port)

        self.timeout = max_timeout

        self.connected = False

    
    def log(self, what):
        with open(self.session_log, "a") as f:
            f.write(f"{what}\n\n")
    

    def connect(self):
        skt = self.tcp_socket()
        skt.settimeout(self.timeout)

        print(f"Attempting to connect to server IP {self.server_ip} on port {self.server_port}...")

        try:
            skt.connect(self.server_addr)
        except Exception as e:
            print("Cannot connect to server at this time.")
            print(f"Reason: {e}")
            skt.close()
            return
        
        self.connected = True
        self.log(f"Connected to server on local address {skt.getsockname()}.")
        print("Connected.")

        with open(self.session_log, "w") as f:
            pass

        self.connection = skt

        self.listener = threading.Thread(target=self.listen)
        self.listener.start()

        try:
            while self.connected:
                msg = input("Send to server: ").strip()

                if not self.connected:
                    print("Connection no longer active, aborting.")
                    break

                if msg:
                    self.connection.send(msg.encode())

        except KeyboardInterrupt:
            print("Interrupted, ending connection.")
        
        finally:
            self.connected = False
        

    def listen(self):
        while self.connected:
            try:
                data = self.connection.recv(1024)
            except socket.timeout:
                continue

            if not data:
                print("Connection to server has closed.")
                self.connected = False
                break

            self.log(data.strip().decode())
    

c = Client("192.168.10.205", 44534)

c.connect()