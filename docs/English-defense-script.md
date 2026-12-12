# English defense script

Suggested duration: about 6 minutes, including the 24-second demo.


## Slide 1

Notes
Bobrovskij, 20 seconds. Hello. We are presenting our Terraria knowledge assistant. Our goal is to help players find answers and check the source information behind them.
Sources
https://github.com/Ovs-H/Terraria-rag-system
Original team presentation: Presentations & Docs/Stack & Golden_Set.pptx


## Slide 2

Notes
Bobrovskij, 35 seconds. Terraria has detailed rules for bosses, crafting and progression. Searching several Wiki pages can take time. Our system retrieves relevant passages and asks a language model to answer from that context. The user can inspect the passages rather than relying only on model memory.
Sources
Terraria Wiki snapshots in dataset_raw/


## Slide 3

Notes
Bobrovskij, 25 seconds. I prepared the question set, worked on evaluation and prepared presentations. Bozoyan developed the main system and worked on metrics. Epifanov handles deployment and project maintenance. Each of us will explain our part today.
Sources
Responsibilities confirmed by the team on 12 December 2026


## Slide 4

Notes
Bozoyan, 40 seconds. We collect Wiki text with Requests and BeautifulSoup. We split it into overlapping word chunks. The deployed model is multilingual E5 base. We store normalized vectors in Qdrant and rank them by cosine similarity. Streamlit provides the interface. OpenRouter gives access to GPT OSS 120B. The request chain uses ordinary Python functions.
Sources
https://github.com/Ovs-H/Terraria-rag-system
https://huggingface.co/intfloat/multilingual-e5-base
https://qdrant.tech/
https://docs.streamlit.io/


## Slide 5

Notes
Bozoyan, 50 seconds. During indexing, we split the Wiki text into chunks of 250 words with an overlap of 50 words. E5 encodes each passage and Qdrant stores the vectors and metadata. At question time, we encode the query with the query prefix, retrieve the top five passages and pass them to the language model. The response and retrieved passages appear together in the interface.
Sources
source/indexer.py
source/search.py
source/generation.py


## Slide 6

Notes
Epifanov, 40 seconds. We run Terraria separately from existing services on the server. The Streamlit app is available on port 8502. It uses its own Qdrant container and persistent data volume. The containers restart automatically. Model files come from a read-only cache. Keys stay in a private environment file on the server.
Sources
Server verification, 12 December 2026
http://85.143.66.169:8502


## Slide 7

Notes
Epifanov, 40 seconds. Show the demo video or open the live interface. Ask how to summon Duke Fishron. Explain that the answer requires a Truffle Worm and fishing in the Ocean. Expand a retrieved passage and show that the user can check it. Similarity measures retrieval relevance, not the probability that the answer is correct.
Sources
Live browser test, 12 December 2026
http://85.143.66.169:8502


## Slide 8

Notes
Bozoyan, 50 seconds. We evaluate the same twenty questions from our original golden set. The workbook contains each answer, retrieved context and per-question scores. The judge model is GPT 4o mini, separate from the generator. These scores estimate quality on a small in-domain set. They do not prove general reliability. Any missing value means evaluation failed. We also reviewed questions with misleading premises.
Sources
evaluation/golden_set.json
evaluation/ragas_results.xlsx
https://docs.ragas.io/


## Slide 9

Notes
Epifanov, 35 seconds. CPU-only PyTorch reduces unnecessary installation size. Separate containers avoid port conflicts with other projects. Correct proxy configuration allows the server to reach the language model. We still have limitations: only twenty pages, version-dependent facts, and chunks that may exceed the embedding model token limit. Future work should improve chunking and add a broader test set.
Sources
Deployment logs and source code, 12 December 2026


## Slide 10

Notes
Bobrovskij, 20 seconds. The repository contains our code, source snapshots, evaluation data and deployment instructions. Our main knowledge source is Terraria Wiki. Thank you. We are ready for questions.
Sources
https://github.com/Ovs-H/Terraria-rag-system
https://terraria.wiki.gg/
https://docs.ragas.io/
