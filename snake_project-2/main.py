"""
Snake Game  Entry Point
Run: python main.py
"""

from game import GameController
from storage import save_score, print_leaderboard, get_high_score


def menu():
    print("\n" + "" * 40)
    print("            SNAKE GAME  ")
    print("" * 40)
    print("  [1] Play")
    print("  [2] Leaderboard")
    print("  [3] Quit")
    print("" * 40)


def main():
    while True:
        menu()
        choice = input("  Choose: ").strip()

        if choice == "1":
            name = input("  Enter your name: ").strip() or "Player"
            print("\n  Get ready! Press any movement key to start.")
            print("  Controls: W=Up  S=Down  A=Left  D=Right  Q=Quit")
            input("  Press Enter to begin...")
            controller = GameController(name)
            final_score = controller.run()
            save_score(name, final_score)
            high = get_high_score()
            print(f"\n  Game Over! Your score: {final_score}")
            if final_score >= high:
                print("   New High Score!")
            input("  Press Enter to continue...")

        elif choice == "2":
            print_leaderboard()
            input("  Press Enter to go back...")

        elif choice == "3":
            print("  Goodbye! \n")
            break


if __name__ == "__main__":
    main()
