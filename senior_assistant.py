import argparse
from voice_core import respond, WELCOME

def main():
    parser = argparse.ArgumentParser(description="Local senior-services demonstration")
    parser.add_argument("question", nargs="*", help="Ask one question or omit for interactive mode")
    args = parser.parse_args()
    if args.question:
        print(respond(" ".join(args.question)).message)
        return
    print(WELCOME)
    while True:
        try:
            reply = respond(input("> "))
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return
        print(reply.message)
        if reply.close:
            return

if __name__ == "__main__":
    main()
