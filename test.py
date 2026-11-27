from agent import Agent

analyst = Agent.create("analyst")
developer = Agent.create("developer")
tester = Agent.create("tester")

FILE = "index.html"
MESSAGE = "Сделай простой сайт витрина магазина"

print("Разработчик взял в работу")
code = developer.ask(MESSAGE)
developer.save(code, FILE)
