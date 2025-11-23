import socket
import threading

usernames = {}  # Stores {ip: name}


def receiver(sock):
    while True:
        try:
            data, addr = sock.recvfrom(4096)
            msg = data.decode(errors="ignore")

            # Parse protocol: TYPE|NAME|MESSAGE
            parts = msg.split("|", 2)
            if len(parts) < 2:
                continue

            mtype = parts[0]
            name = parts[1]

            # Save username
            usernames[addr[0]] = name

            # JOIN message
            if mtype == "JOIN":
                print(f"\n🟢 {name} joined the chat!\n> ", end="")
                continue

            # CHAT message
            if mtype == "MSG" and len(parts) == 3:
                message = parts[2]
                print(f"\n{name}: {message}\n> ", end="")
        except Exception as e:
            print(f"\n[Receiver Error]: {e}")


def sender(sock, target_ip, port, name):
    # Announce join
    join_packet = f"JOIN|{name}|"
    sock.sendto(join_packet.encode(), (target_ip, port))

    # Send messages
    while True:
        try:
            msg = input("> ")
            if msg.lower() == "/exit":
                break

            packet = f"MSG|{name}|{msg}"
            sock.sendto(packet.encode(), (target_ip, port))
        except Exception as e:
            print(f"[Sender Error]: {e}")
            break


def main():
    print("=========================================")
    print("            UDP CHAT TOOL                ")
    print("=========================================")
    print("1 - Receiver Only")
    print("2 - Sender Only")
    print("3 - Full Chat (Send + Receive)")
    print("4 - Exit")
    print("=========================================")

    choice = input("Choose an option: ").strip()

    if choice == "1":  # Receiver only
        name = input("Enter your chat name: ").strip()
        while True:
            try:
                port = int(input("Enter port to listen on: "))
                break
            except ValueError:
                print("Enter a valid number!")

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(("0.0.0.0", port))
        threading.Thread(target=receiver, args=(sock,), daemon=True).start()

        print(f"🟢 Listening on port {port}. Press Ctrl+C to exit.")
        while True:
            pass  # Keep main thread alive

    elif choice == "2":  # Sender only
        name = input("Enter your chat name: ").strip()
        target_ip = input("Enter target IP (broadcast: 255.255.255.255): ").strip()
        while True:
            try:
                port = int(input("Enter target port: "))
                break
            except ValueError:
                print("Enter a valid number!")

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

        sender(sock, target_ip, port, name)

    elif choice == "3":  # Full Chat
        name = input("Enter your chat name: ").strip()
        print("\n--- Receiver Setup ---")
        while True:
            try:
                r_port = int(input("Enter port to listen on: "))
                break
            except ValueError:
                print("Enter a valid number!")

        print("\n--- Sender Setup ---")
        target_ip = input("Enter target IP (broadcast: 255.255.255.255): ").strip()
        while True:
            try:
                s_port = int(input("Enter target port: "))
                break
            except ValueError:
                print("Enter a valid number!")

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.bind(("0.0.0.0", r_port))

        threading.Thread(target=receiver, args=(sock,), daemon=True).start()
        sender(sock, target_ip, s_port, name)

    else:
        print("Exiting...")


if __name__ == "__main__":
    main()
