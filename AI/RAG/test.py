from chunker import chunker
from embedder import embedder

test_dir = "./materials"
chunks = chunker(test_dir)
embeddings = embedder(chunks)

print(f"Generated embeddings for {len(chunks)} chunks.")