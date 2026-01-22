from json import load
from os.path import dirname
from requests import get
from html import unescape
from random import shuffle
from os import system
from os import name as SYSNAME


clear_terminal = lambda: system("cls") if SYSNAME == "nt" else system("clear")


DIRNAME = dirname(__file__)
CONFIG_PATH = f"{DIRNAME}\\quiz_config.json"

with open(CONFIG_PATH, "r") as f:
    CONFIG = load(f)

API = CONFIG["API"]
COUNT = CONFIG["count"]


def get_questions(amount: int = 10) -> dict:
    try:
        rsp = get(f"{API}{amount}")

        if rsp.status_code != 200:
            raise RuntimeError(f"API returned non-zero code: {rsp.status_code}.\n\nResponse -> {rsp.content}")
        
        r = rsp.json()["results"]
        nr = []

        for q in r:
            t, qs = q["type"], unescape(q["question"])
            ans = [q["correct_answer"]]
            ans.extend(q["incorrect_answers"])

            ans = [unescape(i) for i in ans]

            final = {
                "type": t,
                "question": qs,
                "correct": ans[0],
                "incorrect": ans[1:]
            }

            nr.append(final)

        return nr
    
    except (Exception, BaseException) as e:
        raise RuntimeError(f"Failed to send request: {e}")


def ask_question(question: str, answer: str, options: list[str]) -> int:
    a,b,c,d = options
    as_string = f"A - {a}\nB - {b}\nC - {c}\nD - {d}\n"

    question += ":\n"

    ans_idx = options.index(answer)

    while True:
        clear_terminal()
        print(question)
        print(as_string)

        choice = input("A, B, C or D?: ").strip().lower()

        if (not choice) | (choice not in "abcd"):
            continue

        return "abcd".index(choice) == ans_idx


def main():
    print(F"Fetching {COUNT} questions...")

    try:
        question_set = get_questions(COUNT)
        print("Success.")
    except Exception as e:
        print(f"Failed to intialize quiz: {e}")
        print("**Usually due to rate limiting, wait a moment and try again.**")
        return
    
    score = 0
    asked = 0
    manual = False
    
    for info in question_set:
        try:
            question = info["question"]
            correct = info["correct"]
            incorrect = info["incorrect"]

            coll = [correct, *incorrect]
            shuffle(coll)

            result = ask_question(question, correct, coll)
            score += result
            asked += 1

            print()
            
            print("Correct!" if result else "incorrect.")
            print(f"The correct answer was: {correct}\n")

            print(f"Score: {score}/{asked}\n")

            print(f"{COUNT-asked} more to go!\n")

            input("ENTER TO CONTINUE: ")
        except KeyboardInterrupt:
            manual = True
            break

    clear_terminal()

    if manual:
        print("Quiz exited early.")

    print("Final score:\n")
    print(f"Questions asked: {asked}")
    print(f"Score: {score}")
    print(f"Percent: {((score/asked)*100):.2f}%\n")

    input("ENTER TO END: ")
    

if __name__ == "__main__":
    main()