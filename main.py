from agent.loop import Agent
import readline

def main():
    agent = Agent()
    print(f"{agent.name} is here. Enter \"/?\" for help.")

    while True:
        try:
            user_input = input("\nUser: ").strip()
            if not user_input:
                continue

            if user_input.lower() in ("/?", "/help"):
                print("""
                    Commands: [prefix][command] e.g. /help
                    help: Displays this help message
                    exit: Exit the program
                """)
                continue

            if user_input.lower() in ("/exit"):
                print(f"Conversation saved to {agent.save_msg()}.")
                print("Fuck off cunt")
                break

            # else:
            #     print(f"Unknown command: {user_input}")
            #     continue

            agent.run(user_input)

        except KeyboardInterrupt:
            print(f"Conversation saved to {agent.save_msg()}.")
            print("Fuck off nigga")
            break

if __name__ == "__main__":
    main()
