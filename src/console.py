import json
import time
import urllib.request
import urllib.error
import urllib.parse

API = "http://127.0.0.1:8765"


def api_request(path, method="GET", data=None):
    body = None

    if data is not None:
        body = json.dumps(data).encode("utf-8")

    request = urllib.request.Request(
        API + path,
        data=body,
        method=method,
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))

    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8")
        print(f"API error: {details}")
    except Exception as error:
        print(f"Connection error: {error}")

    return None


def show_channels():
    channels = api_request("/channels")

    if channels is None:
        return

    print("\nAvailable Discord channels:\n")

    for channel in channels:
        print(
            f"Server: {channel['server']} | "
            f"Channel: #{channel['channel']} | "
            f"ID: {channel['id']}"
        )

    print()


def display_messages(messages):
    for message in messages:
        print(f"{message['author']}: {message['content']}")


def monitor_channel(channel_id, last_message_id):

    print("\n========== LIVE CHAT ==========")
    print("Monitoring new messages. Press Ctrl+C to stop.\n")

    try:
        while True:
            params = urllib.parse.urlencode({
                "channel_id": channel_id,
                "after_id": last_message_id
            })

            result = api_request("/messages?" + params)

            if result is not None:
                for message in result.get("messages", []):
                    print(
                        f"{message['author']}: "
                        f"{message['content']}",
                        flush=True
                    )

                    last_message_id = message["id"]

            time.sleep(1.5)

    except KeyboardInterrupt:
        print("\n\nStopped monitoring.")
        print("Vegeta is still online.\n")


def send_message(channel_id, message):

    result = api_request(
        "/send",
        method="POST",
        data={
            "channel_id": channel_id,
            "message": message
        }
    )

    if not result or result.get("status") != "success":
        return

    print("\n========== PREVIOUS MESSAGES ==========")
    display_messages(result["previous_messages"])

    print("\n========== VEGETA ==========")
    display_messages(result["sent_messages"])

    print("\nVegeta has delivered your message.")

    monitor_channel(
        channel_id,
        result["last_message_id"]
    )


def main():

    print("=" * 38)
    print("          VEGETA CONSOLE")
    print("=" * 38)

    print("Commands:")
    print("  channels                 List Discord channels")
    print("  say <channel ID> <text>  Send and monitor a message")
    print("  help                     Show commands")
    print("  quit                     Exit console")
    print()

    while True:
        try:
            command = input("Vegeta> ").strip()

            if not command:
                continue

            if command.lower() == "quit":
                print("Console closed.")
                break

            if command.lower() == "help":
                print(
                    "channels | say <channel ID> <message> | quit\n"
                )
                continue

            if command.lower() == "channels":
                show_channels()
                continue

            parts = command.split(maxsplit=2)

            if len(parts) == 3 and parts[0].lower() == "say":
                send_message(parts[1], parts[2])
                continue

            print("Invalid command. Type 'help' for instructions.\n")

        except (KeyboardInterrupt, EOFError):
            print("\nConsole closed.")
            break


if __name__ == "__main__":
    main()