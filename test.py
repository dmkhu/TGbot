from agent import Agent

analyst = Agent.create("analyst")
developer = Agent.create("developer")
tester = Agent.create("tester")

FILE = "index.html"
MESSAGE = "Create a website that features a light bulb you can turn on and off!"

print("Разработчик взял в работу")
code = developer.ask(MESSAGE)
developer.save(code, FILE)
