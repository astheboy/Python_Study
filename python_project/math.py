import random

def generate_question(digit, place_value):
  """주어진 자릿수와 자리 값에 대한 수학 문제를 생성합니다.

  Args:
    digit: 정답으로 나와야 하는 숫자 (0-9)
    place_value: 자릿값 (일, 십, 백, 천, 만)

  Returns:
    문제 문자열
  """

  operations = [
      (lambda x: x + random.randint(1, 5), f"보다 {random.randint(1, 5)} 큰 수"),
      (lambda x: x - random.randint(1, 5), f"보다 {random.randint(1, 5)} 작은 수"),
      (lambda x: x * random.randint(2, 9), f"에 {random.randint(2, 9)}를 곱한 수"),
      (lambda x: round(x / random.randint(2, 9)), f"를 {random.randint(2, 9)}로 나눈 수"),
  ]
  rounding_options = {
      "일": (1, ["반올림", "올림", "버림"]),
      "십": (10, ["반올림", "올림", "버림"]),
      "백": (100, ["반올림"]),
      "천": (1000, ["반올림"]),
      "만": (10000, ["반올림"]),
  }

  target_number = digit * 10**(place_value // 10000)  # 자릿값에 맞게 숫자 생성
  rounding_value, rounding_methods = rounding_options[place_value]

  operation, operation_text = random.choice(operations)
  rounding_method = random.choice(rounding_methods)

  if rounding_method == "반올림":
    range_start = target_number - rounding_value // 2 + 1
    range_end = target_number + rounding_value // 2
  elif rounding_method == "올림":
    range_start = target_number + 1
    range_end = target_number + rounding_value
  else:  # 버림
    range_start = target_number
    range_end = target_number + rounding_value - 1

  random_number = random.uniform(range_start, range_end)
  result = operation(random_number)

  question = (
      f"{result}을 {rounding_value}의 자리에서 {rounding_method}한 후 "
      f"{operation_text}의 {place_value} 자리 숫자는 무엇일까요?"
  )
  return question

def main():
  """5자리 숫자를 생성하고 각 자릿수에 대한 문제를 생성하는 퀴즈 웹 앱을 만듭니다."""
  random_number = random.randint(10000, 99999)
  digits = [int(d) for d in str(random_number)]

  html = f"""
  <!DOCTYPE html>
  <html>
  <head>
    <title>숫자 퀴즈</title>
  </head>
  <body>
    <h1>숫자 퀴즈</h1>
    <p>다음 문제를 풀고 5자리 숫자를 맞춰보세요!</p>
    <ol>
  """

  place_values = ["만", "천", "백", "십", "일"]
  for i in range(5):
      question = generate_question(digits[i], place_values[i])
      html += f"<li>{question}</li>"

  html += f"""
    </ol>
  </body>
  </html>
  """

  print(html)

  # render_html(htmlSource=html)

if __name__ == "__main__":
  main()

