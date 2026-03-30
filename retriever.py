import os
import yaml

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

def get_device():
    return "cpu" # default to cpu

def load_config(philosopher):
    config_path = os.path.join("philosophers", philosopher, "config.yaml")

    if not os.path.exists(config_path):
        raise FileNotFoundError(
            f"Config not found at '{config_path}'.\n"
        )

    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def load_vectorstore(index_path, embeddings):
    if not os.path.exists(os.path.join(index_path, "index.faiss")):
        raise FileNotFoundError(
            f"No FAISS index found at '{index_path}'.\n"
            f"Run python ingest.py --philosopher <name>  to create the index first."
        )

    vectorstore = FAISS.load_local( index_path, embeddings, allow_dangerous_deserialization=True)
    return vectorstore


def get_retriever(philosopher):

    config     = load_config(philosopher)
    index_path = config["paths"]["index"]
    top_k      = config["retrieval"]["top_k"]

    # load the same embedding model used during ingestion
    # must be identical — different model = wrong similarity scores
    
    device = get_device()

    embeddings = HuggingFaceEmbeddings(
        model_name = "BAAI/bge-small-en-v1.5",
        model_kwargs  = {"device": device},
        encode_kwargs = {"normalize_embeddings": True}
    )

    vectorstore = load_vectorstore(index_path, embeddings)

    retriever = vectorstore.as_retriever(
        search_type = "similarity",
        search_kwargs = {"k": top_k}
    )
    return retriever