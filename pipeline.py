from agent import Agent
from tokens import get_token

TOKEN = get_token("TOKEN_GIT")

def run_pipeline(message: str, file: str = "index.html") -> dict:

    developer = Agent.create("developer")

    code = developer.ask(message)

    developer.save(code, file)

    developer.deploy(file, TOKEN)
    return {"status": "готово", "file": "https://dmkhu.github.io/testAI/"}