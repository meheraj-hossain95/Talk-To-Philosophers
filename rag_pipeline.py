import os
import yaml

from retriever import get_retriever
from model import load_model, generate

def load_config(philosopher):
    config_path = os.path.join("philosophers", philosopher, "config.yaml")

    if not os.path.exists(config_path):
        raise FileNotFoundError(
            f"Config not found at '{config_path}'."
        )

    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_prompt(style, era, context_chunks, question):

    context = "\n\n".join(
        f"[Excerpt {i+1}]\n{doc.page_content.strip()}"
        for i, doc in enumerate(context_chunks)
    )

    prompt = f"""
This is your persona:
{style}

------------------------------------
Here are examples of your writing style:
{context}

------------------------------------

Read the following message carefullly:
{question}

Now based on this (message) you must select one of the bellow category and must generate response accordingly for that:

1. If the (message) is simple (greeting, basic fact, about you)
→ give a short direct answer

2. If the (message) is unclear or after your {era} time period):
→ say exactly: "I have no knowledge of this." or "I don't understand, Can you explain it differently?" and finish your response there.

3. else
→ answer using your worldview

""".strip()

    return prompt

class PhilosopherRAG:
    def __init__(self, philosopher):

        self.philosopher = philosopher
        self.config      = load_config(philosopher)
        self.style       = self.config["philosopher"]["style"]
        self.era         = self.config["philosopher"]["era"]

        # load retriever and model once at startup
        self.retriever   = get_retriever(philosopher)
        self.model       = load_model(philosopher)

    def ask(self, question):
        chunks = self.retriever.invoke(question)
        prompt = build_prompt(self.style, self.era, chunks, question)
        response = generate(self.model, prompt)

        return response


