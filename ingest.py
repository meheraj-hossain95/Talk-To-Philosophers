import os
import re
import yaml
import argparse

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

def get_device():
    return "cpu" # use "cuda" if torch.cuda.is_available() else "cpu"

def load_config(philosopher):
    config_path = os.path.join("philosophers", philosopher, "config.yaml")

    if not os.path.exists(config_path):
        raise FileNotFoundError(
            f"Could not find config at '{config_path}'.\n"
            f"Make sure you created philosophers/{philosopher}/config.yaml"
        )

    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def clean_text(text):

    text = re.sub(r".*?\*\*\* START OF.*?\*\*\*", "", text, flags=re.DOTALL)
    text = re.sub(r"\*\*\* END OF.*", "", text, flags=re.DOTALL)
    text = re.sub(r"^[\s\-_=*#]{3,}$", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*-?\s*\d+\s*-?\s*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"\[Footnote[^\]]*\]", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\[.*?\]", "", text)
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2014", " - ").replace("\u2013", " - ")
    lines = [line.rstrip() for line in text.splitlines()]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.strip()

    return text

def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def load_data(data_path):
    all_text = []

    if os.path.isdir(data_path):
        for filename in sorted(os.listdir(data_path)):
            filepath = os.path.join(data_path, filename)
            if filename.lower().endswith('.txt'):
                print(f"  Loading TXT: {filename}")
                with open(filepath, "r", encoding="utf-8") as f:
                    all_text.append(f.read())
            elif filename.lower().endswith('.pdf'):
                print(f"  Loading PDF: {filename}")
                all_text.append(read_pdf(filepath))
    else:
        if data_path.lower().endswith('.pdf'):
            print(f"Loading PDF from '{data_path}' ...")
            all_text.append(read_pdf(data_path))
        else:
            print(f"Loading text from '{data_path}' ...")
            with open(data_path, "r", encoding="utf-8") as f:
                all_text.append(f.read())

    combined = "\n\n".join(all_text)
    print(f"Raw text loaded — {len(combined):,} characters.")
    return combined

def check_text(text, philosopher):
    lines      = text.splitlines()
    word_count = len(text.split())
    print(f"\nText stats for {philosopher}")
    print(f"   Total characters : {len(text):,}")
    print(f"   Total words      : {word_count:,}")
    print(f"   Total lines      : {len(lines):,}")

def build_index(philosopher):
    config     = load_config(philosopher)
    data_path  = config["paths"]["data"]
    index_path = config["paths"]["index"]

    if os.path.exists(os.path.join(index_path, "index.faiss")):
        print(f"Index for {philosopher} already exists at '{index_path}'")
        return

    if not os.path.exists(data_path):
        raise FileNotFoundError(
            f"Data path not found at '{data_path}'.\n"
        )

    raw_text = load_data(data_path)

    print("=> Cleaning text")
    clean = clean_text(raw_text)
    check_text(clean, philosopher)

    print("=> Splitting into chunks")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size    = 400,   
        chunk_overlap = 40,   
        separators    = ["\n\n", "\n", ".", " "]
    )
    chunks = splitter.create_documents([clean])
    print(f"{len(chunks)} chunks created.")

    device = get_device()
    embeddings = HuggingFaceEmbeddings(
        model_name    = "BAAI/bge-small-en-v1.5", 
        # Use better models if you have the GPU power.
        model_kwargs  = {"device": device},
        encode_kwargs = {"normalize_embeddings": True}
    )

    print("=> Building FAISS index")
    vectorstore = FAISS.from_documents(chunks, embeddings)

    os.makedirs(index_path, exist_ok=True)
    vectorstore.save_local(index_path)
    print(f"Index saved to '{index_path}'")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build FAISS index")
    parser.add_argument("--philosopher", required=True)
    args = parser.parse_args()

    base_path = "philosophers"

    if args.philosopher == "all":
        for name in os.listdir(base_path):
            folder = os.path.join(base_path, name)

            if os.path.isdir(folder):
                try:
                    build_index(name)
                except Exception as e:
                    print(f"Skipped {name}: {e}")
    else:
        build_index(args.philosopher)