from agent import Agent
from tokens import get_token

TOKEN = get_token("TOKEN_GIT")

def run_pipeline(message: str, file: str = "index.html") -> dict:

    developer = Agent.create("developer")
    tester = Agent.create("tester")

    code = developer.ask(message)
    testResult = tester.ask(code)

    if tester.check(testResult) == 0:
        developer.save(code, file)
    else:
        developer.save(developer.ask(code + "\nИсправь:\n" + testResult), file)

    developer.deploy(file, TOKEN)
    return {"status": "готово", "file": "https://dmkhu.github.io/testAI/"}