# Personal Messenger

A simple client-server messaging application built with Python using TCP sockets, threading, and JSON.

This project started as a learning exercise to explore network programming, client-server communication, and the fundamentals of building messaging applications.

## Features

- TCP socket communication between clients and the server
- Multiple simultaneous client connections
- Username registration when connecting
- Prevention of duplicate usernames among connected users
- Private messaging between online users
- Offline recipient detection
- Message length validation (maximum 2,000 characters)
- JSON-based communication
- UTF-8 support for multilingual messages
- Basic connection and disconnection handling

## Technologies

- **Python** - Programming language
- **Socket** - Network communication
- **Threading** - Handling multiple clients concurrently
- **JSON** - Message serialization
- **UTF-8** - Text encoding

## Project Structure

    Personal-Messenger/
    ├── Client.py
    ├── Server.py
    └── README.md

## Getting Started

### Requirements

- Python 3
- Two or more terminal sessions for testing multiple clients

### Running the Server

Start the server first:

    python Server.py

### Running the Client

Open another terminal and run:

    python Client.py

Run the client in additional terminals to connect multiple users.

**Note:** The current configuration uses `127.0.0.1`, so the server and clients are intended to run on the same machine.

## Available Commands

| Command | Description |
|---|---|
| `/msg username message` | Send a private message |
| `/quit` | Disconnect from the server |

## Current Status

This project is under active development and is primarily intended for learning and experimentation.

It is not production-ready and does not currently provide persistent accounts, message storage, or end-to-end encryption.

## Learning Goals & Roadmap

The main goal is to improve programming and software development skills through practical implementation.

Planned improvements include:

- [ ] Improve code structure and maintainability
- [ ] Add better error handling and input validation
- [ ] Introduce persistent user accounts
- [ ] Implement group messaging
- [ ] Add message history and database integration
- [ ] Explore web-based interfaces
- [ ] Learn and apply fundamental security principles

## Disclaimer

This project is educational. It is not designed for handling sensitive information or secure real-world communication.

## Author

**Erfan Rasouli**
