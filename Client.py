
import socket
import threading
import json

HOST = "127.0.0.1"
PORT = 1234


def send_json(client_socket, data):

    message = json.dumps(
        data,
        ensure_ascii=False
    ) + "\n"

    client_socket.sendall(message.encode("utf-8"))


def receive_messages(reader):

    while True:

        try:
            line = reader.readline()

            if not line:
                print("\nDisconnected from server.")
                break

            data = json.loads(line)

            message_type = data.get("type")

            if message_type == "message":

                sender = data.get("sender")
                content = data.get("content")

                print(f"\n[{sender}]: {content}")

            elif message_type == "status":

                print(f"\n[Server]: {data.get('message')}")

            elif message_type == "error":

                print(f"\n[Error]: {data.get('message')}")

        except (OSError, ValueError, json.JSONDecodeError):
            print("\nConnection error.")
            break


def start_client():

    client_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    try:

        client_socket.connect((HOST, PORT))

        reader = client_socket.makefile(
            "r",
            encoding="utf-8"
        )

        print("Connected to server!")

        # Step 1: Receive username request
        line = reader.readline()

        if not line:
            print("Server closed the connection.")
            return

        data = json.loads(line)

        if data.get("type") != "username_request":
            print("Unexpected server response.")
            return

        # Step 2: Enter username
        username = input("Username: ").strip()

        send_json(
            client_socket,
            {
                "type": "username",
                "username": username
            }
        )

        # Step 3: Receive login response
        line = reader.readline()

        if not line:
            print("Server closed the connection.")
            return

        data = json.loads(line)

        if data.get("type") == "error":
            print(data.get("message"))
            return

        if data.get("type") != "welcome":
            print("Login failed.")
            return

        print(data.get("message"))

        # Step 4: Start receiving thread
        receive_thread = threading.Thread(
            target=receive_messages,
            args=(reader,),
            daemon=True
        )

        receive_thread.start()

        print("\nCommands:")
        print("/msg username message")
        print("/quit\n")

        # Step 5: Send messages
        while True:

            message = input("You: ").strip()

            if message.lower() == "/quit":
                break

            if message.startswith("/msg "):

                parts = message.split(" ", 2)

                if len(parts) < 3:
                    print("Usage: /msg username message")
                    continue

                recipient = parts[1]
                content = parts[2]

                send_json(
                    client_socket,
                    {
                        "type": "message",
                        "recipient": recipient,
                        "content": content
                    }
                )

            else:

                print("Invalid command.")

    except ConnectionRefusedError:
        print("Could not connect to server.")

    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Error: {error}")

    finally:

        try:
            client_socket.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

        client_socket.close()


if __name__ == "__main__":
    start_client()
