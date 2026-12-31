"""Retrieval: Foundry File Search (core) and Azure AI Search (optional)."""

from __future__ import annotations

from functools import lru_cache
from typing import Annotated

from .config import DATA_DIR, credential, settings
from .foundry import openai_client

VECTOR_STORE_NAME = "carecompanion-policies"
INDEX_NAME = "carecompanion-policies"
EMBEDDING_DIMENSIONS = 3072  # text-embedding-3-large


def policy_files():
    return sorted((DATA_DIR / "policies").glob("*.md"))


def ensure_vector_store(recreate: bool = False) -> str:
    """Return the ID of the policy vector store, creating and filling it if needed."""
    client = openai_client()
    existing = [s for s in client.vector_stores.list() if s.name == VECTOR_STORE_NAME]
    if existing and not recreate:
        return existing[0].id
    for store in existing:
        client.vector_stores.delete(store.id)
    store = client.vector_stores.create(name=VECTOR_STORE_NAME)
    for path in policy_files():
        with path.open("rb") as handle:
            result = client.vector_stores.files.upload_and_poll(vector_store_id=store.id, file=handle)
        if result.status != "completed":
            raise RuntimeError(f"Indexing {path.name} failed: {result.last_error}")
    return store.id


# ---------- Azure AI Search (optional lab) ----------


def split_sections(text: str, source: str) -> list[dict]:
    """Chunk a Markdown policy by level-2 heading, keeping the title for context."""
    title = text.splitlines()[0].lstrip("# ").strip()
    chunks = []
    for number, section in enumerate(text.split("\n## ")[1:], start=1):
        heading, _, body = section.partition("\n")
        chunks.append(
            {
                "id": f"{source.removesuffix('.md')}-{number}",
                "title": f"{title}: {heading.strip()}",
                "content": body.strip(),
                "source": source,
            }
        )
    return chunks


def embed(texts: list[str]) -> list[list[float]]:
    from openai import OpenAI
    from azure.identity import get_bearer_token_provider

    client = OpenAI(
        base_url=settings().resource_endpoint.rstrip("/") + "/openai/v1/",
        api_key=get_bearer_token_provider(credential(), "https://ai.azure.com/.default"),
    )
    response = client.embeddings.create(model=settings().embedding_model, input=texts)
    return [item.embedding for item in response.data]


def _search_endpoint() -> str:
    if not settings().search_endpoint:
        raise SystemExit("SEARCH_ENDPOINT is empty. Re-run setup with -WithSearch.")
    return settings().search_endpoint


@lru_cache
def search_client():
    from azure.search.documents import SearchClient

    return SearchClient(_search_endpoint(), INDEX_NAME, credential())


def build_search_index() -> int:
    """Create the index, then chunk, embed and upload the policy documents."""
    from azure.search.documents.indexes import SearchIndexClient
    from azure.search.documents.indexes import models as m

    index = m.SearchIndex(
        name=INDEX_NAME,
        fields=[
            m.SimpleField(name="id", type="Edm.String", key=True),
            m.SearchableField(name="title", type="Edm.String"),
            m.SearchableField(name="content", type="Edm.String"),
            m.SimpleField(name="source", type="Edm.String", filterable=True),
            m.SearchField(
                name="vector",
                type="Collection(Edm.Single)",
                searchable=True,
                vector_search_dimensions=EMBEDDING_DIMENSIONS,
                vector_search_profile_name="default",
            ),
        ],
        vector_search=m.VectorSearch(
            algorithms=[m.HnswAlgorithmConfiguration(name="hnsw")],
            profiles=[m.VectorSearchProfile(name="default", algorithm_configuration_name="hnsw")],
        ),
        semantic_search=m.SemanticSearch(
            default_configuration_name="default",
            configurations=[
                m.SemanticConfiguration(
                    name="default",
                    prioritized_fields=m.SemanticPrioritizedFields(
                        title_field=m.SemanticField(field_name="title"),
                        content_fields=[m.SemanticField(field_name="content")],
                    ),
                )
            ],
        ),
    )
    SearchIndexClient(_search_endpoint(), credential()).create_or_update_index(index)

    chunks = [c for path in policy_files() for c in split_sections(path.read_text(encoding="utf-8"), path.name)]
    for chunk, vector in zip(chunks, embed([f"{c['title']}\n{c['content']}" for c in chunks])):
        chunk["vector"] = vector
    results = search_client().merge_or_upload_documents(chunks)
    failed = [r.key for r in results if not r.succeeded]
    if failed:
        raise RuntimeError(f"Failed to index: {failed}")
    return len(chunks)


def search_policies(question: Annotated[str, "The policy question to search for"]) -> str:
    """Search hospital policies. Returns passages with their source file."""
    from azure.search.documents.models import VectorizedQuery

    results = search_client().search(
        search_text=question,
        vector_queries=[VectorizedQuery(vector=embed([question])[0], k_nearest_neighbors=5, fields="vector")],
        query_type="semantic",
        semantic_configuration_name="default",
        select=["title", "content", "source"],
        top=3,
    )
    passages = [f"[source: {r['source']}] {r['title']}\n{r['content']}" for r in results]
    return "\n\n".join(passages) or "No matching policy found."
