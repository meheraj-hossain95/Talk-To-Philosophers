# Talk To Philosophers

A small local RAG project that lets you chat with philosophers through a simple Streamlit interface.

This project brings together retrieval, local models, and a simple interface to make classic philosophy feel more interactive, conversational, and easier to explore.

![Welcome page of the UI](welcome_page.png)

## What this project does

- Lets you choose a philosopher from the welcome screen
- Retrieves passages from that philosopher's source texts
- Builds a prompt around their tone, worldview, and time period
- Generates a response with a local Ollama model

Right now the project includes:

- Marcus Aurelius
- Rene Descartes

## Stack

- `Streamlit` for the UI
- `FAISS` for vector search
- `sentence-transformers` embeddings with `BAAI/bge-small-en-v1.5`
- `Ollama` for local generation
- `LangChain` helpers for retrieval and model wiring

## Project structure

```text
.
├── app.py                 # Streamlit app
├── ingest.py              # Builds FAISS indexes from source texts
├── rag_pipeline.py        # Prompt building + retrieval + generation flow
├── retriever.py           # Loads embeddings and retriever
├── model.py               # Loads Ollama model and cleans responses
├── philosophers/          # Persona configs and avatar images
├── data/                  # Source texts / PDFs
└── indexes/               # Saved FAISS indexes
```

## How to run it

1. Create and activate a virtual environment.
2. Install the dependencies:

```bash
pip install -r requirements.txt
```

3. Make sure Ollama is installed and the model from the config is available:

```bash
ollama pull qwen3:1.7b
```

4. Build the indexes if needed:

```bash
python ingest.py --philosopher all
```

You can also build one philosopher at a time:

```bash
python ingest.py --philosopher marcus_aurelius
python ingest.py --philosopher rene_descartes
```

5. Start the app:

```bash
streamlit run app.py
```

## How it works

Each philosopher has:

- a `config.yaml` file with their name, style, era, model, and retrieval settings
- a source text or PDF in `data/`
- a FAISS index stored in `indexes/`

When you ask a question, the app:

1. retrieves relevant text chunks
2. builds a philosopher-specific prompt
3. sends that prompt to the local model
4. returns the answer in the chat UI

The prompt also tries to keep the response inside the philosopher's worldview and time period. If a question is too unclear or too far outside that historical context, the app is designed to say it does not know.

## How to get better results

If you want stronger answers, the two biggest upgrades are:

- using a better Ollama model for generation
- using a stronger embedding model for retrieval

### Change the chat model

The model is set inside each philosopher config file.

- `philosophers/marcus_aurelius/config.yaml`
- `philosophers/rene_descartes/config.yaml`

Look for:

```yaml
model:
  name: qwen3:1.7b
```

Replace that with the Ollama model you want to use, then pull it:

```bash
ollama pull <your-model-name>
```

### Change the embedding model

The embedding model is currently set in two places, and both must match:

- `ingest.py`
- `retriever.py`

Look for:

```python
model_name = "BAAI/bge-small-en-v1.5"
```

If you change the embedding model, use the same model name in both files.

### Important after changing embeddings

If you switch to a new embedding model, you need to rebuild the FAISS indexes.

This matters because:

- the saved index was built with the old embeddings
- `ingest.py` skips rebuilding if an index already exists

So after changing the embedding model:

1. remove the old files inside `indexes/<philosopher>/`
2. run `python ingest.py --philosopher <name>`

Or rebuild everything:

```bash
python ingest.py --philosopher all
```

### Other small things you can tune

- `retrieval.top_k` in each philosopher `config.yaml` controls how many chunks are retrieved
- chunk size and overlap can be adjusted in `ingest.py`
- philosopher tone, writing style, and era behavior are defined in each `config.yaml`

## Adding a new philosopher

To add another thinker, you would usually:

1. create `philosophers/<name>/config.yaml`
2. add an `avatar.png`
3. place the source text in `data/`
4. point the config paths to the right data and index folder
5. run `python ingest.py --philosopher <name>`

## Notes

- The app currently runs on CPU by default.
- The included model in the configs is `qwen3:1.7b`.
- The default embedding model is `BAAI/bge-small-en-v1.5`.
- This repo is best thought of as a learning project and a foundation to build on, not a finished product.

## Future ideas

- add more philosophers
- improve prompt quality and era filtering
- support better models or fine-tuned checkpoints
- add source citations in the UI
- improve retrieval and chunking strategy

## Why I made this

I wanted philosophy to feel less like a static textbook and more like a conversation.

This project is a small step in that direction.

## Final note

If this project helps you learn something, build something, or explore philosophy in a different way, feel free to make it your own.

There is still a lot of room to improve it, but that is also part of the fun.

Licensed under the MIT License.
