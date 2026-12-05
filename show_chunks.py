import sys

from rag import retrieve

question = " ".join(sys.argv[1:]).strip() or "Who built the Badshahi Mosque and when?"
print(f"Question: {question}\n")
for rank, chunk in enumerate(retrieve(question), start=1):
    print(f"{rank}. source: {chunk['source']} | chunk_index: {chunk['chunk_index']} "
          f"| similarity: {chunk['similarity']:.4f}")
    print(f"   {chunk['text'][:150]}...\n")
