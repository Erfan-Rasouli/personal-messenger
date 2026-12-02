
import socket
import threading
import json

HOST = "127.0.0.1"
PORT = 1234

# Connected users
clients = {}

# Protect shared data
clients_lock = threading.Lock()


def send_json(client_socket, send_lock, data):
    """Send a JSON message to a client."""

    try:
        message = json.dumps(
            data,
            ensure_ascii=False
        ) + "\n"

        with send_lock:
            client_socket.sendall(message.encode("utf-8"))

        return True

    except OSError:
        return False


def handle_client(client_socket, client_address):

    username = None
    reader = client_socket.makefile(
        "r",
        encoding="utf-8"
    )

    send_lock = threading.Lock()

    try:
        # Step 1: Request username
        send_json(
            client_socket,
            send_lock,
            {"type": "username_request"}
        )

        # Step 2: Receive username
        line = reader.readline()

        if not line:
            return

        data = json.loads(line)

        if data.get("type") != "username":
            return

        username = data.get("username", "").strip()

        if (
            not username
            or len(username) > 20
            or " " in username
        ):
            send_json(
                client_socket,
                send_lock,
                {
                    "type": "error",
                    "message": "Invalid username"
                }
            )
            return

        # Step 3: Register user
        with clients_lock:

            if username in clients:
                send_json(
                    client_socket,
                    send_lock,
                    {
                        "type": "error",
                        "message": "Username already taken"
                    }
                )
                return

            clients[username] = {
                "socket": client_socket,
                "lock": send_lock
            }

        print(f"{username} connected")

        send_json(
            client_socket,
            send_lock,
            {
                "type": "welcome",
                "message": f"Welcome {username}"
            }
        )

        # Step 4: Receive messages
        while True:

            line = reader.readline()

            if not line:
                break

            data = json.loads(line)

            if data.get("type") != "message":
                continue

            recipient = data.get("recipient", "").strip()
            content = data.get("content", "").strip()

            if not recipient or not content:
                continue

            if len(content) > 2000:
                send_json(
                    client_socket,
                    send_lock,
                    {
                        "type": "error",
                        "message": "Message is too long"
                    }
                )
                continue

            # Find recipient
            with clients_lock:
                recipient_data = clients.get(recipient)

            if recipient_data is None:

                send_json(
                    client_socket,
                    send_lock,
                    {
                        "type": "status",
                        "message": f"{recipient} is offline"
                    }
                )

                continue

            # Forward message
            delivered = send_json(
                recipient_data["socket"],
                recipient_data["lock"],
                {
                    "type": "message",
                    "sender": username,
                    "content": content
                }
            )

            if delivered:

                send_json(
                    client_socket,
                    send_lock,
                    {
                        "type": "status",
                        "message": "Message sent"
                    }
                )

            else:

                send_json(
                    client_socket,
                    send_lock,
                    {
                        "type": "status",
                        "message": "Delivery failed"
                    }
                )

    except (ConnectionResetError, OSError, ValueError, json.JSONDecodeError):
        pass

    finally:

        # Remove disconnected user
        if username is not None:

            with clients_lock:

                if (
                    username in clients
                    and clients[username]["socket"] is client_socket
                ):
                    del clients[username]

            print(f"{username} disconnected")

        reader.close()
        client_socket.close()


def start_server():

    server_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server_socket.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server_socket.bind((HOST, PORT))
    server_socket.listen()

    print(f"Server is running on {HOST}:{PORT}")

    try:

        while True:

            client_socket, client_address = server_socket.accept()

            print(f"New connection: {client_address}")

            thread = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address),
                daemon=True
            )

            thread.start()

    except KeyboardInterrupt:
        print("\nServer shutting down...")

    finally:
        server_socket.close()


if __name__ == "__main__":
    start_server()
