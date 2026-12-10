from calculator_task import Calculator


def main():
    calc = Calculator()
    while True:
        try:
            line = input("> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if line.strip() in ("exit", "quit"):
            break
        if not line.strip():
            continue
        try:
            print(calc.evaluate(line))
        except SyntaxError as e:
            print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()


