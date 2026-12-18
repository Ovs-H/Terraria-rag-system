"""Evaluate actual RAG outputs; saves per-question scores and run provenance."""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "source"))
from sentence_transformers import SentenceTransformer
from search import search, MODEL_NAME
from qdrant_store import get_client
from generation import SYSTEM_PROMPT, generate_answer

def main():
    from ragas import EvaluationDataset, SingleTurnSample, evaluate
    from ragas.metrics import faithfulness, answer_relevancy, context_precision, context_recall, answer_correctness
    from ragas.llms import LangchainLLMWrapper
    from ragas.embeddings import LangchainEmbeddingsWrapper
    from langchain_openai import ChatOpenAI
    from langchain_core.embeddings import Embeddings
    from ragas.run_config import RunConfig
    root = Path(__file__).parent
    golden = json.loads((root / "golden_set.json").read_text())
    prompt_id = hashlib.sha256(SYSTEM_PROMPT.encode()).hexdigest()[:12]
    root = root / "runs" / prompt_id
    root.mkdir(parents=True, exist_ok=True)
    (root / "prompt.txt").write_text(SYSTEM_PROMPT, encoding="utf-8")
    print(f"Evaluation output: {root}")
    model = SentenceTransformer(MODEL_NAME, device="cpu")
    class LocalEmbeddings(Embeddings):
        def embed_documents(self, texts):
            return model.encode(["passage: " + t for t in texts], normalize_embeddings=True).tolist()
        def embed_query(self, text):
            return model.encode("query: " + text, normalize_embeddings=True).tolist()
    client = get_client()
    output_path = root / "responses.json"
    outputs = json.loads(output_path.read_text()) if output_path.exists() else []
    for row in golden[len(outputs):]:
        contexts = search(row["question"], client, model, 5)
        answer = generate_answer(row["question"], contexts)
        outputs.append(dict(row, answer=answer, contexts=[r["text"] for r in contexts], sources=[r["source"] for r in contexts]))
        output_path.write_text(json.dumps(outputs, ensure_ascii=False, indent=2))
        print("Generated", len(outputs), flush=True)
    llm_name = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")
    judge_name = os.getenv("RAGAS_MODEL", "openai/gpt-4o-mini")
    judge = LangchainLLMWrapper(ChatOpenAI(model=judge_name, api_key=os.environ["OPENROUTER_API_KEY"], base_url="https://openrouter.ai/api/v1", temperature=0, max_tokens=2048, timeout=120, max_retries=2))
    samples = [SingleTurnSample(user_input=r["question"], response=r["answer"], retrieved_contexts=r["contexts"], reference=r["reference"]) for r in outputs]
    result = evaluate(EvaluationDataset(samples=samples), metrics=[faithfulness, answer_relevancy, context_precision, context_recall, answer_correctness], llm=judge, embeddings=LangchainEmbeddingsWrapper(LocalEmbeddings()), run_config=RunConfig(timeout=180, max_retries=2, max_workers=4), raise_exceptions=False)
    frame = result.to_pandas()
    frame.to_csv(root / "ragas_results.csv", index=False)
    import pandas as pd
    with pd.ExcelWriter(root / "ragas_results.xlsx", engine="xlsxwriter") as writer:
        frame.to_excel(writer, sheet_name="Per question", index=False)
        frame.select_dtypes("number").agg(["mean", "count"]).to_excel(writer, sheet_name="Summary")
        pd.DataFrame([{"prompt_id": prompt_id, "timestamp_utc":datetime.now(timezone.utc).isoformat(), "embedding_model":MODEL_NAME, "llm":llm_name, "judge":judge_name, "top_k":5, "questions":len(samples), "reference_status":"Team golden questions; reference answers drafted from bundled Wiki texts; review before final defense", "limitation":"LLM judge is an automated estimate; NaN means metric failed, not zero."}]).to_excel(writer, sheet_name="Run metadata", index=False)
    print(frame.select_dtypes("number").mean(), flush=True)

if __name__ == "__main__":
    main()
