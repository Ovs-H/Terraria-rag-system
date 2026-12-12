# Deployment and verification

## Active classroom deployment

- URL: http://85.143.66.169:8502
- Host project directory: `/home/adminuser/terraria-rag`
- App: `terraria-app`, public port 8502
- Database: `terraria-qdrant`, no public database port
- Dataset: 20 bundled Wiki pages, 392 chunks
- Embeddings: `intfloat/multilingual-e5-base`
- Generation: `openai/gpt-oss-120b`, OpenRouter
- Judge: `openai/gpt-4o-mini`, OpenRouter

The host runs other projects. Operate only on Terraria containers. The router
forwards TCP 8502 to the host. Existing forwarding rules remain separate.

The server deployment reuses an existing image containing the required Python
libraries and mounts a model cache read-only. This avoids downloading PyTorch
again. The root Dockerfile is the independent, portable build for a fresh host.
Do not treat the shared image as a permanent package registry dependency.

## Verification

```bash
curl -f http://127.0.0.1:8502/_stcore/health
docker logs --tail 40 terraria-app
docker exec terraria-app python -c "from qdrant_client import QdrantClient; print(QdrantClient(url='http://qdrant:6333').count('terraria_chunks', exact=True))"
```

Open the public URL and ask `How do I summon Duke Fishron?`. Confirm an answer
and five source panels appear. Health checks alone do not prove RAG works.

## Evaluation

```bash
docker exec terraria-app python evaluation/run_evaluation.py
```

Generated outputs are in `evaluation/`. The private `.env` contains the key and
proxy configuration and is excluded from Git. The app requires the server's
network proxy for API access. `host.docker.internal` must resolve to the host
gateway inside the container.

## Before the defense

1. Open the public application from the presentation laptop.
2. Keep the downloaded demo video available as an offline fallback.
3. Keep the Excel evaluation workbook available.
4. Review the golden reference answers and version-dependent facts.
5. Upload the Excel workbook to the course Drive folder.

Do not restart the host to troubleshoot this application. For an app restart,
restart only `terraria-app`. Keep the persistent Qdrant volume.
