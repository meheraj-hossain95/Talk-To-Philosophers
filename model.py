import re
import yaml
import os

from langchain_ollama import ChatOllama

def load_config(philosopher):
    config_path = os.path.join("philosophers", philosopher, "config.yaml")

    if not os.path.exists(config_path):
        raise FileNotFoundError(
            f"Config not found at '{config_path}'."
        )

    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def clean_response(text):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def load_model(philosopher):
    config     = load_config(philosopher)
    model_name = config["model"]["name"]

    #model = ChatOllama(model = model_name, temperature = 0.4, num_predict = 2)
    model = ChatOllama(model=model_name, temperature=0.3, top_p=0.9, top_k = 30, num_predict=192, repeat_penalty=1.12)
    return model


def generate(model, prompt):
    response = model.invoke(prompt)

    if isinstance(response.content, list):
        text = " ".join(
            block.get("text", "")
            for block in response.content
            if isinstance(block, dict) and block.get("type") == "text"
        )
    else:
        text = response.content
    text = clean_response(text)

    return text

