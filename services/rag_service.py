"""RAG service with ChromaDB and OpenAI-compatible embeddings for MatchDay 360."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import streamlit as st

from utils.config import CHROMA_DIR, DATA_DIR, OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_EMBEDDING_MODEL, GEMINI_ENABLED
from utils.helpers import get_user_context

logger = logging.getLogger(__name__)

FAQ_PATH = DATA_DIR / "faq.pdf"


class RAGService:
    """PDF -> ChromaDB -> RetrievalQA pipeline for stadium FAQ."""

    def __init__(self) -> None:
        self._vectorstore = None
        self._qa_chain = None
        self._initialized = False

    def _ensure_initialized(self) -> bool:
        """Lazy-initialize the RAG pipeline."""
        if self._initialized:
            return True
        if not GEMINI_ENABLED:
            logger.warning("RAG unavailable: OPENROUTER_API_KEY not configured")
            return False
        if not FAQ_PATH.exists():
            logger.warning("RAG unavailable: faq.pdf not found at %s", FAQ_PATH)
            return False
        try:
            self._build_pipeline()
            self._initialized = True
            return True
        except Exception as exc:
            logger.error("RAG initialization failed: %s", exc)
            return False

    def _build_pipeline(self) -> None:
        """Build the full RAG pipeline."""
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        from langchain_community.document_loaders import PyPDFLoader
        from langchain_community.vectorstores import Chroma
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_openai import ChatOpenAI, OpenAIEmbeddings

        loader = PyPDFLoader(str(FAQ_PATH))
        documents = loader.load()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        chunks = splitter.split_documents(documents)
        logger.info("Split FAQ into %d chunks", len(chunks))

        embeddings = OpenAIEmbeddings(
            base_url="https://openrouter.ai/api/v1",
            api_key=OPENROUTER_API_KEY,
            model=OPENROUTER_EMBEDDING_MODEL,
        )

        self._vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            persist_directory=str(CHROMA_DIR),
        )

        llm = ChatOpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=OPENROUTER_API_KEY,
            model=OPENROUTER_MODEL,
            temperature=0.3,
        )

        retriever = self._vectorstore.as_retriever(search_kwargs={"k": 4})

        def _format_docs(docs: list) -> str:
            return "\n\n".join(doc.page_content for doc in docs)

        prompt = ChatPromptTemplate.from_template(
            """You are MatchDay 360 stadium assistant. Answer the question based on the
            provided stadium FAQ context. Be helpful, accurate, and concise.
            If the answer is not in the context, say so and provide general guidance.

            User context: {user_context}

            Context: {context}

            Question: {input}

            Answer:"""
        )

        def _retrieve_and_answer(inputs: dict[str, str]) -> dict[str, str]:
            docs = retriever.invoke(inputs["input"])
            context = _format_docs(docs)
            response = llm.invoke(
                prompt.format(
                    user_context=inputs.get("user_context", ""),
                    context=context,
                    input=inputs["input"],
                )
            )
            content = response.content if hasattr(response, "content") else str(response)
            return {"answer": content}

        self._qa_chain = _retrieve_and_answer
        logger.info("RAG pipeline built successfully")

    @property
    def is_available(self) -> bool:
        """Check if RAG service is available."""
        return self._ensure_initialized()

    def query(self, question: str, user: dict[str, Any] | None = None) -> str:
        """Query the RAG pipeline with a user question."""
        if not self._ensure_initialized() or self._qa_chain is None:
            return self._fallback_answer(question)

        try:
            result = self._qa_chain(
                {
                    "input": question,
                    "user_context": get_user_context(user),
                }
            )
            answer = result.get("answer", "")
            if answer:
                return answer
            return self._fallback_answer(question)
        except Exception as exc:
            logger.error("RAG query failed: %s", exc)
            return self._fallback_answer(question)

    @staticmethod
    def _fallback_answer(question: str) -> str:
        """Keyword-based fallback when RAG is unavailable."""
        q = question.lower()
        faq_answers = {
            "prohibited": (
                "Prohibited items include: weapons, fireworks, large umbrellas, "
                "alcohol, professional cameras, drones, and items larger than 40x40x20 cm. "
                "Small personal bags are allowed after security screening."
            ),
            "gate": (
                "Gates A, B, and C are the main entrances. Gate A serves Sections A and VIP, "
                "Gate B serves Section B and general admission, Gate C serves Section C. "
                "Gates open 3 hours before kickoff."
            ),
            "accessibility": (
                "All stadiums feature wheelchair-accessible entrances, ramps, elevators, "
                "dedicated seating areas, accessible restrooms, and hearing loop systems. "
                "Contact guest services for companion seating arrangements."
            ),
            "food": (
                "Food courts are located near Gates A and B, offering international cuisine, "
                "local specialties, vegetarian/vegan options, and allergen-free meals. "
                "Outside food is not permitted."
            ),
            "parking": (
                "Parking lots P1-P4 surround the stadium. P1 and P2 are closest to main gates. "
                "Pre-book parking online for guaranteed spots. EV charging available in P3."
            ),
            "medical": (
                "Medical stations are located at the Lobby, near each gate, and in every section. "
                "First aid staff are available throughout the venue. AED devices are at all medical points."
            ),
            "ticket": (
                "Digital tickets on the FIFA app are preferred. Physical tickets must have intact "
                "security holograms. One ticket per person — no re-entry without a hand stamp."
            ),
            "wifi": (
                "Free stadium WiFi is available — connect to 'FIFA-Stadium-WiFi'. "
                "MatchDay 360 works offline for navigation and seat finding."
            ),
        }

        for keyword, answer in faq_answers.items():
            if keyword in q:
                return answer

        return (
            "I can help with stadium rules, gate information, accessibility, food options, "
            "parking, medical services, and ticket policies. Please ask a specific question! "
            "(Running in demo mode — configure OPENROUTER_API_KEY for full RAG-powered answers.)"
        )


@st.cache_resource
def get_rag_service() -> RAGService:
    """Cached RAG service singleton."""
    return RAGService()


rag_service = get_rag_service()
