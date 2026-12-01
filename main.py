import random
import re
from collections import defaultdict


def load_corpus(filepath: str) -> str:
  """Зарежда текстовия корпус от файл."""
  with open(filepath, "r", encoding="utf-8") as f:
    return f.read().strip()


def tokenize(text: str) -> list[str]:

  """Разбива текста на думи и препинателни знаци като отделни токени."""

  return re.findall(r"\w+|[^\w\s]", text, flags=re.UNICODE)


def build_markov_chain(tokens: list[str], order: int = 2) -> dict:
  """Изгражда речник: състояние (кортеж от 'order' токена) -> списък от следващи токени."""
  if order < 1:
    raise ValueError("Редът на веригата трябва да е поне 1.")
  if len(tokens) <= order:
    raise ValueError("Корпусът е твърде кратък за избрания ред на веригата.")

  chain = defaultdict(list)
  for i in range(len(tokens) - order):
    state = tuple(tokens[i : i + order])
    next_token = tokens[i + order]
    chain[state].append(next_token)
  return dict(chain)


def format_tokens(tokens: list[str]) -> str:

  """Сглобява токените в текст без ненужен интервал преди препинателен знак."""

  text = " ".join(tokens)
  text = re.sub(r"\s+([,.!?;:…])", r"\1", text)
  text = re.sub(r"([„(])\s+", r"\1", text)
  text = re.sub(r"\s+([”)])", r"\1", text)
  return text


def generate_text(
    chain: dict,
    order: int = 2,
    max_tokens: int = 50,
    fallback_chain: dict | None = None,
    seed: int | None = None,
) -> str:

  """Генерира текст с марковска верига от зададен ред."""

  if seed is not None:
    random.seed(seed)

  if not chain:
    return ""

  states = list(chain.keys())
  current_state = random.choice(states)
  result = list(current_state)

  while len(result) < max_tokens:
    candidates = chain.get(current_state)

    # Ако текущото състояние няма продължение (често при кратък корпус),
    # пробваме по-кратък контекст (fallback) или избираме ново начално състояние.
    if not candidates and fallback_chain and order > 1:
      short_state = current_state[-(order - 1) :]
      candidates = fallback_chain.get(short_state)

    if not candidates:
      current_state = random.choice(states)
      result.extend(current_state)
      continue

    next_token = random.choice(candidates)
    result.append(next_token)
    current_state = tuple(result[-order:])

  return format_tokens(result[:max_tokens])


def main():
  corpus_path = "corpus.txt"
  order = 3  # Смени на 2 за 2-ри ред или на 3 за 3-ти ред

  try:
    text = load_corpus(corpus_path)
  except FileNotFoundError:
    print(
        f"Не е намерен '{corpus_path}'. Ще използвам вграден примерен корпус.\n"
    )
    text = (
        "Всяка вечер градът утихва бавно и светлините по улиците светват един"
        " по един. Под хладното небе вятърът минава през празните улици, а"
        " далечен шум напомня, че нощта едва започва. Всяка стъпка звучи ясно"
        " върху мокрия паваж, докато облаците бавно закриват луната."
    )

  tokens = tokenize(text)
  chain = build_markov_chain(tokens, order=order)
  fallback_chain = (
      build_markov_chain(tokens, order=order - 1) if order > 1 else None
  )

  print(f"Избран ред на марковската верига: {order}")
  print(f"Общ брой токени в корпуса: {len(tokens)}")
  print(f"Брой уникални състояния: {len(chain)}\n")

  for i in range(1, 4):
    sample = generate_text(
        chain=chain,
        order=order,
        max_tokens=45,
        fallback_chain=fallback_chain,
        seed=40 + i,
    )
    print(f"Пример {i}: {sample}\n")


if __name__ == "__main__":
  main()