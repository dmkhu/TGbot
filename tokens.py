import yaml

def get_token(token_name: str, file_path: str = "tokens.yaml") -> str:

    with open(file_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    
    if not data or token_name not in data:
        raise KeyError(f"Токен '{token_name}' не найден в {file_path}")
    
    return str(data[token_name])