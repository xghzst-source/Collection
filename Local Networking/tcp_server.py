import socket, threading, time

class Server:
    empty_socket = lambda self=None: socket.socket()
    udp_socket = lambda self=None: socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    tcp_socket = lambda self=None: socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    session_log = "session_log.txt"

    max_reached_notice = "The server has reached the maximum amount of allowed connections, please try again later.".encode()


    def __init__(self, port=37364, max_connections=5, backlog=128):
        self.set_ip()
        self.port = port

        self.connection_backlog = backlog
        
        self.addr = (self.ip, self.port)

        self.client_connections = {}
        self.max_connections = max_connections

        self.inbox = {}

        self.connections_open = True
        self.connection_manager = threading.Thread(target=self.manage_connections)

        with open(self.session_log, "w") as f:
            pass

        self.connection_manager.start()
    

    def log(self, who, what):
        with open(self.session_log, "a") as f:
            f.write(f"[{who}] {what}\n\n")

    
    def set_ip(self):
        s = self.udp_socket()

        s.connect(("8.8.8.8", 80))

        name = s.getsockname()[0]

        s.close()

        self.ip = name


    def close_connections(self):
        self.connections_open = False
        self.connection_manager.join()

    
    def client_listener(self, skt: socket.socket):
        ip, port = skt.getpeername()
        skt.settimeout(1.0)

        has_user = False

        while self.connections_open:
            try:
                data = skt.recv(1024)
            except socket.timeout:
                continue

            if not data:
                break

            if has_user:
                a = self.inbox.get(ip)
                msg = data.strip().decode()

                if a:
                    a.append(msg)
                else:
                    a = [msg]

                self.inbox[ip] = a
                self.broadcast(username, msg)
            else:
                has_user = True

                tmp = self.client_connections.get(ip)
                tmp[1] = username = data.strip().decode()

                self.client_connections[ip] = tmp
                self.broadcast("SERVER", f"{username} has joined the chat, welcome!")

        ref = username if has_user else ip

        print(f"Client ({ref}) disconnected.")
        self.client_connections.pop(ip)
        skt.close()

        self.broadcast("SERVER", f"{username if has_user else "lurker"} has left the chat, goodbye!")

    
    def manage_connections(self):
        skt = self.tcp_socket()

        try:
            skt.bind(self.addr)
        except OSError:
            skt = self.empty_socket()
            skt.setsockopt(socket.IPPROTO_TCP, socket.SO_REUSEADDR, 1)
            skt.bind(self.addr)

        skt.listen(self.connection_backlog)
        skt.settimeout(1.0)

        print(f"Server ({self.ip}) listening on port {self.port}...")

        while self.connections_open:
            try:
                conn, client = skt.accept()
            except TimeoutError:
                continue

            if len(self.client_connections) >= self.max_connections:
                conn.send(self.max_reached_notice)
                conn.close()

                self.log("SERVER", f"{client[0]} refused, not enough room.")
                print("Client refused, no room at the inn.")
                continue

            ip, port = client

            self.client_connections[ip] = [conn, None]

            self.message_client(ip, "Welcome! Please send your desired username as your first message.")

            threading.Thread(target=self.client_listener, args=[conn]).start()
            print(f"New client ({ip}) connected.")
        
        print("Server shutting down, no longer looking for active connections.")

        try:
            skt.shutdown(socket.SHUT_RDWR)
        except:
            pass

        skt.close()

    
    def message_client(self, who, what):
        client_info = self.client_connections.get(who)

        if not client_info:
            e = f"No client found: {who}"

            self.log("SERVER", e)
            print(e)

            return
        
        conn = client_info[0]

        conn.send(f"[SERVER] {what}".strip().encode())
        self.log(f"SERVER -> {who}", what)
    

    def broadcast(self, who, what):
        if (n := len(self.client_connections)):
            msg = f"[{who}] {what}\n".strip().encode()

            print(f"Sending message to {n} clients...")

            for ip, info in self.client_connections.items():
                conn = info[0]
                conn.send(msg)
        
        else:
            print("No clients connected.")

        self.log(who, what)


s = Server()

try:
    while True:
        try:
            time.sleep(0.5)
        except:
            break
except Exception as e:
    print(f"Ending: {e}")

s.broadcast("SERVER", "Server now shutting down, goodbye!")
s.close_connections()